import { test, expect } from '@playwright/test';
import { waitForPrices, executeTrade, sendChatMessage } from './helpers';

const DEFAULT_TICKERS = [
  'AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA',
  'NVDA', 'META', 'JPM', 'V', 'NFLX',
];

test.describe('Fresh Start', () => {
  test('page loads with FinAlly title', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('h1', { hasText: 'FinAlly' })).toBeVisible();
  });

  test('default watchlist shows 10 tickers', async ({ page }) => {
    await page.goto('/');
    for (const ticker of DEFAULT_TICKERS) {
      await expect(page.locator('text=' + ticker).first()).toBeVisible();
    }
  });

  test('cash balance shows $10,000', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByText('$10,000.00')).toBeVisible();
  });

  test('connection status shows Connected', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByText('Connected')).toBeVisible({ timeout: 10_000 });
  });
});

test.describe('Price Streaming', () => {
  test('prices appear next to watchlist tickers', async ({ page }) => {
    await page.goto('/');
    await waitForPrices(page);
  });

  test('portfolio value displays correctly with no positions', async ({ page }) => {
    await page.goto('/');
    // With no positions, portfolio value equals cash balance: $10,000
    await expect(page.getByText('$10,000.00').first()).toBeVisible();
  });
});

test.describe('Watchlist Management', () => {
  test('add and remove a ticker', async ({ page }) => {
    await page.goto('/');
    await waitForPrices(page);

    // Click "+" to show add ticker input
    await page.getByLabel('Add ticker').click();

    // Type PYPL and add
    const addInput = page.getByPlaceholder('TICKER').first();
    await addInput.fill('PYPL');
    await page.getByRole('button', { name: 'Add' }).click();

    // Verify PYPL appears
    await expect(page.locator('text=PYPL').first()).toBeVisible();

    // Remove PYPL
    await page.getByLabel('Remove PYPL').click();

    // Verify PYPL is gone
    await expect(page.locator('text=PYPL')).toHaveCount(0);
  });
});

test.describe('Trading', () => {
  test('buy and sell shares', async ({ page }) => {
    await page.goto('/');
    await waitForPrices(page);

    // Buy 5 AAPL
    await executeTrade(page, 'AAPL', 5, 'buy');

    // Verify success message
    await expect(page.getByText('BUY 5 AAPL executed')).toBeVisible();

    // Wait for UI to update, then verify cash decreased from $10,000
    await expect(async () => {
      const cashText = await page.getByText('Cash:').locator('..').textContent();
      expect(cashText).toBeDefined();
      // Cash should be less than $10,000 after buying
      const match = cashText!.match(/\$([\d,]+\.\d{2})/);
      expect(match).toBeTruthy();
      const cash = parseFloat(match![1].replace(',', ''));
      expect(cash).toBeLessThan(10_000);
    }).toPass({ timeout: 5_000 });

    // Verify AAPL appears in positions table
    const positionsTable = page.locator('table');
    await expect(positionsTable.getByText('AAPL')).toBeVisible();

    // Sell 5 AAPL
    await executeTrade(page, 'AAPL', 5, 'sell');
    await expect(page.getByText('SELL 5 AAPL executed')).toBeVisible();

    // Verify positions table shows "No positions yet" after selling all
    await expect(page.getByText('No positions yet')).toBeVisible({ timeout: 5_000 });
  });
});

test.describe('Positions Table', () => {
  test('shows correct columns after buying', async ({ page }) => {
    await page.goto('/');
    await waitForPrices(page);

    await executeTrade(page, 'AAPL', 5, 'buy');
    await expect(page.getByText('BUY 5 AAPL executed')).toBeVisible();

    const table = page.locator('table');
    await expect(table).toBeVisible();

    // Verify column headers
    await expect(table.getByText('Ticker')).toBeVisible();
    await expect(table.getByText('Qty')).toBeVisible();
    await expect(table.getByText('Avg Cost')).toBeVisible();
    await expect(table.getByText('Price')).toBeVisible();

    // Verify AAPL row data
    const row = table.locator('tr', { hasText: 'AAPL' });
    await expect(row).toBeVisible();
    await expect(row.getByText('5')).toBeVisible();
  });
});

test.describe('AI Chat', () => {
  test('send a message and receive a response', async ({ page }) => {
    await page.goto('/');

    await sendChatMessage(page, 'hello');

    // Wait for "Thinking..." to appear then disappear
    await expect(page.getByText('Thinking...')).toBeVisible();
    await expect(page.getByText('Thinking...')).toBeHidden({ timeout: 15_000 });

    // Verify assistant response appeared (not the user message)
    const assistantMessages = page.locator('.justify-start .rounded-lg');
    await expect(assistantMessages.first()).toBeVisible();
    const responseText = await assistantMessages.first().textContent();
    expect(responseText!.length).toBeGreaterThan(0);
  });

  test('trade execution via chat shows badge', async ({ page }) => {
    await page.goto('/');
    await waitForPrices(page);

    await sendChatMessage(page, 'buy some AAPL');

    // Wait for response
    await expect(page.getByText('Thinking...')).toBeHidden({ timeout: 15_000 });

    // Look for a trade execution badge (e.g., "BUY ... AAPL")
    await expect(page.locator('text=/BUY.*AAPL/').first()).toBeVisible({ timeout: 5_000 });
  });
});

test.describe('Ticker Selection', () => {
  test('clicking a ticker updates the main chart', async ({ page }) => {
    await page.goto('/');
    await waitForPrices(page);

    // Click on GOOGL in the watchlist
    await page.locator('text=GOOGL').first().click();

    // The main chart heading should show GOOGL
    await expect(page.locator('h3', { hasText: 'GOOGL' })).toBeVisible();
  });
});
