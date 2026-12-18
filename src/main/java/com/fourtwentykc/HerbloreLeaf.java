package com.fourtwentykc;

import lombok.Getter;
import lombok.RequiredArgsConstructor;
import net.runelite.api.gameval.SpriteID;
import net.runelite.client.game.SpriteOverride;

/**
 * The weed leaf in place of the game's Herblore icons: the Stats tab's icon, its glow, and the small icon, each drawn
 * pixel by pixel on the game's own colours for that icon, at its size.
 */
@Getter
@RequiredArgsConstructor
enum HerbloreLeaf implements SpriteOverride
{
	ICON(SpriteID.Staticons.HERBLORE, "herblore_leaf.png"),
	GLOW(SpriteID.StatSilhouette._8, "herblore_leaf_glow.png"),
	SMALL(SpriteID.ClanRankIcons._134, "herblore_leaf_small.png");

	private final int spriteId;
	private final String fileName;
}
