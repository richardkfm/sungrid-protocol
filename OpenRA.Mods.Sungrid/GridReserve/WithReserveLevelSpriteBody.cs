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

using System.Collections.Generic;
using OpenRA.Graphics;
using OpenRA.Mods.Common.Graphics;
using OpenRA.Mods.Common.Traits;
using OpenRA.Mods.Common.Traits.Render;
using OpenRA.Traits;

namespace OpenRA.Mods.Sungrid.GridReserve
{
	[Desc("Sprite body for a Grid Reserve Vault: picks its frame by the Reserve this building holds (frame 0 empty,",
		"the last frame at its Reserve capacity). While the Grid Reserve mode is off it falls back to the owner's",
		"resource storage fill, as WithResourceLevelSpriteBody does. Render-only.")]
	public class WithReserveLevelSpriteBodyInfo : WithSpriteBodyInfo, Requires<GridReserveVaultInfo>
	{
		public override object Create(ActorInitializer init) { return new WithReserveLevelSpriteBody(init, this); }

		public override IEnumerable<IActorPreview> RenderPreviewSprites(ActorPreviewInitializer init, string image, int facings, PaletteReference p)
		{
			if (!EnabledByDefault)
				yield break;

			var anim = new Animation(init.World, image);
			anim.PlayFetchIndex(RenderSprites.NormalizeSequence(anim, init.GetDamageState(), Sequence), () => 0);

			yield return new SpriteActorPreview(anim, () => WVec.Zero, () => 0, p);
		}
	}

	public class WithReserveLevelSpriteBody : WithSpriteBody, INotifyOwnerChanged
	{
		readonly GridReserveVault vault;
		PlayerResources playerResources;

		public WithReserveLevelSpriteBody(ActorInitializer init, WithReserveLevelSpriteBodyInfo info)
			: base(init, info)
		{
			vault = init.Self.Trait<GridReserveVault>();
			playerResources = init.Self.Owner.PlayerActor.Trait<PlayerResources>();
		}

		// Any holding at all shows the first segment and only a full one the last, so an opponent never reads
		// "empty" or "full" off a bank that is neither.
		int Frame()
		{
			var length = DefaultAnimation.CurrentSequence.Length;
			long held = vault.ModeEnabled ? vault.CurrentReserve : playerResources.Resources;
			long full = vault.ModeEnabled ? vault.ReserveCapacity : playerResources.ResourceCapacity;
			if (full <= 0 || held <= 0 || length < 2)
				return 0;

			if (held >= full)
				return length - 1;

			return 1 + (int)(held * (length - 2) / full);
		}

		void ConfigureAnimation(Actor self)
		{
			DefaultAnimation.PlayFetchIndex(NormalizeSequence(self, Info.Sequence), Frame);
		}

		void INotifyOwnerChanged.OnOwnerChanged(Actor self, Player oldOwner, Player newOwner)
		{
			playerResources = newOwner.PlayerActor.Trait<PlayerResources>();
		}

		protected override void TraitEnabled(Actor self)
		{
			base.TraitEnabled(self);
			ConfigureAnimation(self);
		}

		public override void CancelCustomAnimation(Actor self)
		{
			ConfigureAnimation(self);
		}
	}
}
