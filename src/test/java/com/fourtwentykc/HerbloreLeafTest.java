package com.fourtwentykc;

import java.awt.image.BufferedImage;
import net.runelite.api.gameval.SpriteID;
import net.runelite.client.util.ImageUtil;
import org.junit.Test;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

public class HerbloreLeafTest
{
	@Test
	public void theLeafTakesTheGamesHerbloreIcons()
	{
		assertEquals(SpriteID.Staticons.HERBLORE, HerbloreLeaf.ICON.getSpriteId());
		assertEquals(SpriteID.StatSilhouette._8, HerbloreLeaf.GLOW.getSpriteId());
		assertEquals(SpriteID.ClanRankIcons._134, HerbloreLeaf.SMALL.getSpriteId());
	}

	// Each image loads the way RuneLite's SpriteManager loads it (from the override's own class), at the size of the
	// game's own canvas for that icon, every pixel solid or empty as the game's sprites are.
	@Test
	public void eachLeafLoadsAtItsIconsSizeInSolidPixels()
	{
		assertLeaf(HerbloreLeaf.ICON, 25);
		assertLeaf(HerbloreLeaf.GLOW, 25);
		assertLeaf(HerbloreLeaf.SMALL, 13);
	}

	private static void assertLeaf(HerbloreLeaf leaf, int size)
	{
		BufferedImage image = ImageUtil.loadImageResource(leaf.getClass(), leaf.getFileName());
		assertEquals(leaf + " width", size, image.getWidth());
		assertEquals(leaf + " height", size, image.getHeight());
		int drawn = 0;
		for (int y = 0; y < size; y++)
		{
			for (int x = 0; x < size; x++)
			{
				int alpha = image.getRGB(x, y) >>> 24;
				assertTrue(leaf + " pixel " + x + "," + y + " is half see-through", alpha == 0 || alpha == 255);
				drawn += alpha == 255 ? 1 : 0;
			}
		}
		assertTrue(leaf + " is drawn", drawn > size * size / 4);
	}
}
