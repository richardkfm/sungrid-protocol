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

using OpenRA.Graphics;
using OpenRA.Mods.Common.Traits;
using OpenRA.Mods.Common.Traits.Render;
using OpenRA.Traits;

namespace OpenRA.Mods.Sungrid.SunCycle
{
	[Desc("Shows how much charge a PowerStorage holds as an extra sprite overlay on the actor: frame 0 at no charge,",
		"the last frame at full charge. Drawn only while the Sun Cycle is on, as a bank holds no charge otherwise.",
		"Render-only: reads the charge, changes nothing.")]
	sealed class WithChargeLevelOverlayInfo : ConditionalTraitInfo, Requires<WithSpriteBodyInfo>, Requires<RenderSpritesInfo>,
		Requires<PowerStorageInfo>
	{
		[SequenceReference]
		[Desc("Sequence name to use")]
		public readonly string Sequence = "energy";

		[PaletteReference(nameof(IsPlayerPalette))]
		[Desc("Custom palette name.")]
		public readonly string Palette = null;

		[Desc("Custom palette is a player palette BaseName.")]
		public readonly bool IsPlayerPalette = false;

		public override object Create(ActorInitializer init) { return new WithChargeLevelOverlay(init.Self, this); }
	}

	sealed class WithChargeLevelOverlay : ConditionalTrait<WithChargeLevelOverlayInfo>, INotifyDamageStateChanged
	{
		readonly AnimationWithOffset anim;
		readonly WithSpriteBody wsb;

		public WithChargeLevelOverlay(Actor self, WithChargeLevelOverlayInfo info)
			: base(info)
		{
			var rs = self.Trait<RenderSprites>();
			wsb = self.Trait<WithSpriteBody>();
			var storage = self.Trait<PowerStorage>();

			var a = new Animation(self.World, rs.GetImage(self));
			a.PlayFetchIndex(info.Sequence, () => Frame(storage.Charge, storage.FullCharge, a.CurrentSequence.Length));

			anim = new AnimationWithOffset(a, null, () => IsTraitDisabled || !storage.Enabled, 1024);
			rs.Add(anim, info.Palette, info.IsPlayerPalette);
		}

		// Any charge at all lights the first segment and only a full bank lights the last, so "empty" and "full"
		// are never shown for a bank that is neither.
		static int Frame(int charge, int full, int length)
		{
			if (full <= 0 || charge <= 0 || length < 2)
				return 0;

			if (charge >= full)
				return length - 1;

			return 1 + (int)((long)charge * (length - 2) / full);
		}

		void INotifyDamageStateChanged.DamageStateChanged(Actor self, AttackInfo e)
		{
			if (anim.Animation.CurrentSequence != null)
				anim.Animation.ReplaceAnim(wsb.NormalizeSequence(self, Info.Sequence));
		}
	}
}
