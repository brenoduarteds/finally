import { Page, expect } from '@playwright/test';

/**
 * Wait until at least one ticker in the watchlist shows a numeric price (not "--").
 */
export async function waitForPrices(page: Page): Promise<void> {
  // Watchlist rows contain price text like "190.50" — wait until at least one appears
  await expect(async () => {
    const priceTexts = await page
      .locator('.text-xs.text-text-secondary')
      .allTextContents();
    const hasPrice = priceTexts.some((t) => /^\d+\.\d{2}$/.test(t.trim()));
    expect(hasPrice).toBe(true);
  }).toPass({ timeout: 15_000 });
}

/**
 * Fill the trade bar and click Buy or Sell.
 */
export async function executeTrade(
  page: Page,
  ticker: string,
  qty: number,
  side: 'buy' | 'sell',
): Promise<void> {
  // The TradeBar has two inputs: ticker (placeholder "TICKER") and quantity (placeholder "Qty")
  const tradeSection = page.locator('text=Trade').locator('..');
  await tradeSection.getByPlaceholder('TICKER').fill(ticker);
  await tradeSection.getByPlaceholder('Qty').fill(String(qty));
  await tradeSection.getByRole('button', { name: side === 'buy' ? 'Buy' : 'Sell' }).click();
}

/**
 * Type a message in the chat input and click Send.
 */
export async function sendChatMessage(page: Page, message: string): Promise<void> {
  await page.getByPlaceholder('Ask anything...').fill(message);
  await page.getByRole('button', { name: 'Send' }).click();
}
