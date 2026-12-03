#region Copyright & License Information
/*
 * Copyright (c) The OpenRA Developers and Contributors
 * This file is part of OpenRA, which is free software. It is made
 * available to you under the terms of the GNU General Public License
 * as published by the Free Software Foundation, either version 3 of
 * the License, or (at your option) any later version. For more
 * information, see COPYING.
 */
#endregion

using System;
using OpenRA.Mods.Common.Traits;
using OpenRA.Mods.Sungrid.SunCycle;
using OpenRA.Traits;

namespace OpenRA.Mods.Sungrid.GridReserve
{
	[Desc("Converts spendable Credits into the owner's Grid Reserve pool at a capped per-tick rate.",
		"Deposits are irreversible. Requires GridReserveManager on the owner's player actor.")]
	public class GridReserveVaultInfo : TraitInfo
	{
		[Desc("Maximum Reserve this single Vault can hold. Reaching a high Reserve target requires multiple Vaults.")]
		public readonly int Capacity = 8000;

		[Desc("Maximum Credits converted into Reserve per tick. Prevents dumping an entire treasury into Reserve in one move.")]
		public readonly int DepositRate = 3;

		[Desc("Spendable Credits the Vault will never draw the owner below. Vaults bank the *surplus* above this,",
			"not every Credit that arrives - without it a Vault absorbs income the instant it lands and the owner",
			"can never spend anything while any Vault is still filling, which is 'save only', not spend-vs-save.")]
		public readonly int MinimumOperatingBalance = 3000;

		[Desc("Stop depositing once the owner's total Reserve reaches this percentage of the map's Reserve target.",
			"Banking past the target is not just wasted income - it buys an effectively unbreakable Grid Lockdown.",
			"The mode's documented counterplay is that killing a Vault drops the owner below target and cancels the",
			"countdown, which only holds while the total sits at the target rather than well above it. Set to 0 to",
			"disable the ceiling and let Vaults fill to Capacity regardless.")]
		public readonly int MaximumTargetPercent = 100;

		[Desc("Percentage (0-100) of this Vault's held Reserve awarded as Credits to an enemy that destroys or captures it.",
			"The owner loses the whole of the Vault's Reserve either way - it is lost with the building (issue #141).")]
		public readonly int DestructionRewardPercent = 25;

		[GrantedConditionReference]
		[Desc("Condition granted on this actor while the owner's Reserve is at or above the manager's minimap reveal threshold.",
			"Intended to be referenced by a RevealsShroud (ValidRelationships: Enemy) instance on the same actor.")]
		public readonly string BeaconCondition = "gridreserve-beacon";

		public override object Create(ActorInitializer init) { return new GridReserveVault(init.Self, this); }
	}

	public class GridReserveVault : ITick, INotifyKilled, INotifyAddedToWorld, INotifyRemovedFromWorld, INotifyOwnerChanged,
		INotifyCreated, ISync
	{
		readonly GridReserveVaultInfo info;
		PlayerResources playerResources;
		GridReserveManager manager;

		// The Sun Cycle's stored charge, when this building is also a Battery Bank (PowerStorage). The two
		// share Capacity, energy first (PowerStorage.ReserveRoom): a protected share is kept for charge, and a bank
		// absorbing surplus banks no Reserve. Charge never displaces Reserve - PowerStorage only ever charges into
		// space Reserve has left free - so every guarantee below (irreversibility, the target ceiling, Lockdown) is
		// unchanged; energy can only slow banking down and lower what one Vault holds (ReserveCapacity).
		// Null, or disabled, whenever the suncycle option is off, which leaves this trait exactly as before.
		PowerStorage storage;

		int beaconToken = Actor.InvalidConditionToken;

		// Registered with the owner's manager while in the world. A capture takes the building out of the world and
		// back in under the new owner (Actor.ChangeOwnerSync), and an actor out of the world still ticks, so
		// everything here keys off this rather than off the building existing.
		bool registered;

		// Reserve the last removal forfeited, so a capture that follows it can pay the captor the raid reward.
		int forfeitedOnRemoval;

		[VerifySync]
		public int CurrentReserve { get; private set; }

		public int Capacity => info.Capacity;

		// Whether the Grid Reserve mode is on in this match. Read by the sprite body, which shows this Vault's
		// Reserve when it is and the stock storage fill when it is not.
		public bool ModeEnabled => manager.Enabled;

		// The most Reserve this Vault can hold: Capacity, less the Sun Cycle's protected energy share while that
		// option is on.
		public int ReserveCapacity => storage != null && storage.Enabled ? storage.ReserveCapacity : info.Capacity;

		public GridReserveVault(Actor self, GridReserveVaultInfo info)
		{
			this.info = info;
			BindOwner(self.Owner);
		}

		void BindOwner(Player owner)
		{
			playerResources = owner.PlayerActor.Trait<PlayerResources>();
			manager = owner.PlayerActor.Trait<GridReserveManager>();
		}

		void INotifyCreated.Created(Actor self)
		{
			storage = self.TraitOrDefault<PowerStorage>();
		}

		void INotifyAddedToWorld.AddedToWorld(Actor self)
		{
			if (registered)
				return;

			registered = true;
			forfeitedOnRemoval = 0;
			manager.RegisterVault(this);
		}

		void ITick.Tick(Actor self)
		{
			// Unregistered means out of the world (mid-capture) or gone: such a building must not move its owner's
			// Credits into a Reserve nothing can raid any more (issue #141).
			if (!registered || !manager.Enabled)
				return;

			// Sun Cycle on: energy first - see PowerStorage.ReserveRoom (the protected share, no banking while the
			// bank charges, idle charge outside the protected share gives way). Off: the whole Capacity, as always.
			var free = storage != null && storage.Enabled ? storage.ReserveRoom : info.Capacity - CurrentReserve;
			if (free > 0)
			{
				var room = free;

				// Ceiling on the owner's *total* Reserve, not this Vault's: spare Vault capacity is meant to be
				// raid redundancy (somewhere to re-bank after losing one), not extra banked Reserve. Without this
				// a player with more capacity than target simply fills all of it, and every Vault kill during their
				// Lockdown comes off a buffer instead of off the target - so the countdown never cancels.
				// Re-read every tick rather than latched, so a raid that drops the total below target re-opens
				// banking and the owner has to earn the Lockdown back, as docs/GAME_MODES.md describes.
				if (info.MaximumTargetPercent > 0 && manager.Target > 0)
					room = Math.Min(room, (int)((long)manager.Target * info.MaximumTargetPercent / 100) - manager.TotalReserve);

				var wanted = Math.Min(info.DepositRate, room);

				// Only the surplus above the operating balance is bankable. Vaults tick in sequence and each
				// re-reads the current balance, so the floor holds across all of a player's Vaults, not per-Vault.
				var available = playerResources.GetCashAndResources() - manager.MinimumOperatingBalance(info.MinimumOperatingBalance);
				var amount = Math.Min(wanted, available);

				if (amount > 0 && playerResources.TakeCash(amount))
				{
					CurrentReserve += amount;
					manager.AddReserve(amount);
					storage?.YieldToReserve();
				}
			}

			var beaconActive = manager.BeaconActive;
			if (beaconActive && beaconToken == Actor.InvalidConditionToken)
				beaconToken = self.GrantCondition(info.BeaconCondition);
			else if (!beaconActive && beaconToken != Actor.InvalidConditionToken)
				beaconToken = self.RevokeCondition(beaconToken);
		}

		void INotifyKilled.Killed(Actor self, AttackInfo e)
		{
			// Destroying a Vault loses all of its Reserve: it is lost with the building, as docs/GAME_MODES.md has
			// always said. Until issue #141 only half came off the owner's total, and the other half stayed in it
			// while no building held it, out of reach of any raid and of Grid Decay.
			var lost = Unregister();
			PayRaidReward(self.Owner, e.Attacker?.Owner, lost);
		}

		void INotifyRemovedFromWorld.RemovedFromWorld(Actor self)
		{
			// Covers sales, captures and any other removal: Reserve deposits are irreversible, so a Vault that leaves
			// play forfeits its held Reserve outright rather than refunding it. A capture re-adds the building under
			// its new owner straight after, empty (OnOwnerChanged pays that owner the raid reward).
			forfeitedOnRemoval = Unregister();
		}

		void INotifyOwnerChanged.OnOwnerChanged(Actor self, Player oldOwner, Player newOwner)
		{
			// Captured: the bank now banks for its new owner (AddedToWorld registers it with them), and the capture
			// counts as a raid - the old owner has lost what it held, the captor gets the same reward as for
			// destroying it. The Reserve itself does not change hands (issue #141).
			BindOwner(newOwner);
			PayRaidReward(oldOwner, newOwner, forfeitedOnRemoval);
			forfeitedOnRemoval = 0;

			if (beaconToken != Actor.InvalidConditionToken)
				beaconToken = self.RevokeCondition(beaconToken);
		}

		// Takes the Vault off its owner's books, along with everything it held. Returns the Reserve lost.
		int Unregister()
		{
			if (!registered)
				return 0;

			registered = false;
			manager.UnregisterVault(this);

			var lost = CurrentReserve;
			if (lost > 0)
			{
				manager.AddReserve(-lost);
				CurrentReserve = 0;
			}

			return lost;
		}

		void PayRaidReward(Player victim, Player raider, int lost)
		{
			// Only an enemy is paid: an ally's shell landing on the bank, or a captured bank changing hands between
			// allies, is not a raid.
			if (lost <= 0 || raider == null || raider.NonCombatant || raider.RelationshipWith(victim) != PlayerRelationship.Enemy)
				return;

			var reward = lost * info.DestructionRewardPercent / 100;
			if (reward > 0)
				raider.PlayerActor.Trait<PlayerResources>().GiveCash(reward);
		}

		public int ApplyDecay(int percent)
		{
			if (CurrentReserve <= 0 || percent <= 0)
				return 0;

			var amount = CurrentReserve * percent / 100;
			if (amount <= 0)
				return 0;

			CurrentReserve -= amount;
			return amount;
		}
	}
}
