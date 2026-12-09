M={
'STA':('Scaled total accruals (STA)','Accounting reliability','(Net income − operating cash flow) / assets. A high number means reported profit exceeds operating cash by more; investigate why.',False,'%'),
'SNOA':('Net operating assets (SNOA, estimate)','Accounting reliability','(Assets − cash − liabilities + debt) / assets. High net operating assets may indicate more investment in non-cash operating assets; this simplified calculation uses available balances.',False,'%'),
'Z':('Altman Z-score (estimate)','Financial health','1.2 × working capital/assets + 1.4 × retained earnings/assets + 3.3 × operating earnings/assets + 0.6 × market equity/liabilities + 0.999 × sales/assets. Higher suggests lower distress under the original public manufacturing model; not universal.',True,'number'),
'PMAN':('Probability of manipulation (PMAN)','Accounting reliability','A statistical model estimating accounting manipulation risk; not a finding of fraud. The probability model requires validated inputs and calibration not included here.',False,'%'),
'PFD':('Probability of financial distress (PFD)','Financial health','A statistical forecast of distress using accounting and market inputs. The full model is not supported by the saved fields.',False,'%'),
'M-score':('Beneish M-score','Accounting reliability','Eight-variable accounting manipulation warning model. An eight-variable estimate using available data; total depreciation and accrual definitions are approximations. A high score is a warning signal, not proof.',False,'number'),
'F-score':('Piotroski F-score (estimate)','Financial health','Nine binary checks of profits, cash flow, leverage, liquidity, equity issuance and efficiency. All nine tests must be available. Net share issuance is a proxy for gross issuance, so this is an estimate.',True,'number'),
'Quality checks':('Available quality checks (partial)','Financial health','Share of available Piotroski-style checks passed, with at least four checks required. Not a full F-score; different firms may have different checks available.',True,'%'),
'GPA':('Gross profitability (GPA)','Profitability','Gross profit / assets. Higher means more gross profit for each dollar invested in assets.',True,'%'),
'CFOA':('Cash flow on assets (CFOA)','Profitability','Operating cash flow / assets. Shows how much cash operations generate relative to assets.',True,'%'),
'ROA':('Return on assets (ROA)','Profitability','Net income / assets. Shows how efficiently assets produce profit.',True,'%'),
'ROE':('Return on equity (ROE)','Profitability','Net income / positive book equity. A high value can also reflect leverage.',True,'%'),
'ROC':('Return on capital (simplified)','Profitability','Operating earnings / (assets − current liabilities). A simplified measure of operating return on capital.',True,'%'),
'Margin':('Operating margin','Profitability','Operating earnings / revenue. The share of sales left after operating costs.',True,'%'),
'Gross margin':('Gross margin','Profitability','Gross profit / sales. The share of revenue remaining after direct costs.',True,'%'),
'BTM':('Book-to-market (BTM)','Valuation','Book equity / market capitalization. Higher positive values may indicate a cheaper price relative to book value.',True,'%'),
'EY':('EBIT enterprise yield','Valuation','Operating earnings / (market capitalization + debt − cash). High positive values mean more operating earnings per dollar of enterprise value.',True,'%'),
'CFY':('Operating cash flow yield','Valuation','Operating cash flow / market capitalization. A higher positive yield means more cash per dollar of equity value.',True,'%'),
'FCFY':('Free cash flow yield','Valuation','(Operating cash flow − capital spending) / market capitalization.',True,'%'),
'P/E':('Price-to-earnings (P/E)','Valuation','Market capitalization / positive earnings. Lower positive multiples are conventional value signals; high multiples may reflect growth expectations. Loss-making companies have unavailable P/E.',False,'multiple'),
'P/B':('Price-to-book (P/B)','Valuation','Market capitalization / positive book equity. Lower multiples may indicate a cheaper valuation.',False,'multiple'),
'Asset growth':('Asset growth','Growth & consistency','Change in total assets over a consecutive annual period. Rapid growth can also indicate investment risk.',False,'%'),
'Margin growth':('One-year gross margin change','Growth & consistency','Current gross margin minus prior-year gross margin. Not the book’s long-horizon MG.',True,'%'),
'ROA change':('Change in return on assets','Growth & consistency','Difference between current and prior-year net income/assets.',True,'%'),
'Debt ratio':('Debt / assets','Financial health','Total debt divided by total assets. Higher indicates more debt relative to the asset base.',False,'%'),
'Current ratio':('Current ratio','Financial health','Current assets / current liabilities. Higher can indicate more ability to meet near-term obligations.',True,'multiple'),
'Cash conversion':('Cash conversion','Accounting reliability','Operating cash flow / positive net income. Shows cash backing of earnings.',True,'multiple'),
'Revenue growth':('Revenue growth','Growth & consistency','Sales change over a comparable annual period.',True,'%'),
'MS':('Margin stability (MS)','Growth & consistency','Book-specific long-horizon margin stability requires more comparable annual periods than the five-year dataset provides.',True,'number'),
'MG':('Margin growth (MG)','Growth & consistency','Book-specific long-horizon margin growth; different from the available one-year gross margin change.',True,'%'),
'MaxMargin':('Maximum margin rank','Growth & consistency','Combined margin stability and growth rank; requires the underlying long-horizon measures.',True,'number'),
'Long-term profitability':('Long-term profitability','Growth & consistency','Multi-year historical profitability; the book-specific long-horizon measure is not implemented.',True,'%')

,'E/P':('Earnings yield','Valuation','Net income / market capitalization. Higher positive values mean more earnings for each dollar of market equity.',True,'%'),
'Sales yield':('Sales yield','Valuation','Revenue / market capitalization. More sales per dollar of market value; ignores profitability.',True,'%'),
'EBITDA yield':('EBITDA enterprise yield (estimate)','Valuation','(EBIT + depreciation and amortization) / estimated enterprise value.',True,'%')
}

# Original classroom examples, not observed company values.
LESSONS={
'STA':('Are reported profits supported by cash?', 'Profit $15, operating cash $5, assets $100: (15 − 5) ÷ 100 = 10%. A second firm with profit $15 and operating cash $20 has STA of −5%.', 'The first business has a bigger gap between accounting profit and cash. This can reflect normal timing (e.g., credit sales), not necessarily manipulation.'),
'SNOA':('How much of the asset base is tied up in net operating assets?', 'Assets $100, cash $10, liabilities $60 and debt $20: (100 − 10 − 60 + 20) ÷ 100 = 50%.', 'A higher estimate can reflect capital-intensive operations or accumulated accruals. Compare similar industries; this is a simplified ratio.'),
'Z':('Does the business appear financially resilient?', 'Illustrative Z-scores: Company A = 3.2; Company B = 0.9. A has a higher reading in the original model.', 'The five ingredients are liquidity, accumulated profits, operating profits, market equity relative to liabilities, and asset turnover. The original model was developed for public manufacturers; a low score is not a bankruptcy prediction.'),
'PMAN':('How likely is manipulation under a particular statistical model?', 'Illustrative probabilities of 10% and 40% would represent different model estimates, not observed wrongdoing.', 'A probability requires a calibrated model. The M-score is not itself a probability, and no PMAN result is calculated here.'),
'PFD':('How likely is financial distress under a particular model?', 'Illustrative model estimates of 5% and 25% indicate different estimated risks.', 'The score depends on the model, its horizon and calibration. The app does not have a validated PFD model.'),
'M-score':('Do several accounting changes resemble historical warning patterns?', 'An illustrative score of −1.2 is higher (less negative) than −3.0.', 'The eight inputs relate to receivables, margins, asset quality, sales growth, depreciation, overhead, leverage and accruals. A higher reading deserves context, not an accusation. The app uses approximations.'),
'F-score':('How many of nine financial-health checks pass?', 'A firm passing 7 checks scores 7/9; a firm passing 3 scores 3/9.', 'The checks cover positive profit and cash flow, improving profitability, cash exceeding earnings, lower leverage, better liquidity, equity issuance, margin and turnover. Net issuance is a proxy here; incomplete checks do not receive a full score.'),
'Quality checks':('How many measurable quality checks pass?', '4 passes out of 5 available checks = 80%. This is not the same as an F-score of 8/9.', 'Different companies may have different available checks. Compare with care.'),
'GPA':('How much gross profit does the asset base generate?', 'Gross profit $30 ÷ assets $100 = 30%.', 'This focuses on profit before overhead and financing. A high ratio can indicate productive assets but varies by sector.'),
'CFOA':('How efficiently does the business generate operating cash?', 'Operating cash $12 ÷ assets $100 = 12%.', 'Cash generation and accounting profit can differ because of working capital and noncash expenses.'),
'ROA':('How much net profit is produced by assets?', 'Net income $8 ÷ assets $100 = 8%.', 'Useful when comparing businesses with similar asset requirements.'),
'ROE':('How much net profit is generated relative to book equity?', 'Profit $8 ÷ equity $40 = 20%.', 'Debt can increase ROE by reducing the equity denominator. High ROE alone does not prove strong finances.'),
'ROC':('How much operating profit is generated by capital committed to the business?', 'EBIT $12 ÷ (assets $100 − current liabilities $25) = 16%.', 'This simplified capital definition differs from other ROIC formulas. Compare consistently.'),
'Margin':('How much of each dollar of sales remains after operating costs?', 'Operating profit $15 ÷ sales $100 = 15%.', 'A 15% margin means 15 cents of operating earnings per dollar of sales, before interest and tax.'),
'Gross margin':('How much of sales remains after direct production costs?', 'Sales $100 − direct costs $65 = gross profit $35; margin = 35%.', 'The business must still pay overhead, financing and other expenses from that amount.'),
'BTM':('How does accounting equity compare with the historical market value?', 'Book equity $80 ÷ market value $100 = 80% (0.8).', 'Higher positive book-to-market can signal a lower valuation, but assets may be impaired or intangible assets understated.'),
'EY':('How much operating profit is generated relative to the whole business value?', 'Market equity $100 + debt $40 − cash $20 = enterprise value $120; EBIT $12 ÷ $120 = 10%.', 'EBIT excludes financing costs. Enterprise value includes debt and subtracts cash, so this is different from earnings yield. Nonpositive enterprise value is excluded here.'),
'CFY':('How much operating cash is generated relative to market equity?', 'Operating cash $12 ÷ market value $100 = 12%.', 'Positive operating cash is not the same as cash available after investment needs.'),
'FCFY':('How much cash remains after capital expenditure relative to equity value?', 'Operating cash $12 − equipment spending $5 = free cash $7; $7 ÷ $100 = 7%.', 'A business may need large capital spending now to generate future cash; negative free cash flow has several possible causes.'),
'P/E':('How much historical market value corresponds to each dollar of annual profit?', 'Market value $100 ÷ profit $10 = 10×. At $200 for the same profit, P/E = 20×.', 'Lower positive P/E means less value per dollar of existing profit, not a guaranteed bargain. Negative earnings do not yield a meaningful positive P/E.'),
'P/B':('How much historical market value corresponds to book equity?', 'Market value $100 ÷ book equity $50 = 2×.', 'Asset-heavy and intangible-heavy firms may have different typical ratios. Negative equity makes the usual multiple unhelpful.'),
'Asset growth':('How quickly did the asset base expand?', 'Assets rise from $100 to $120: (120 ÷ 100) − 1 = 20%.', 'Growth can come from investment, acquisitions or accounting changes; faster growth is not always better.'),
'Margin growth':('Did gross profit per dollar of sales improve?', 'Gross margin rises from 30% to 35%: an increase of 5 percentage points.', 'Margin improvement differs from revenue growth. This is one-year change, not the book-specific long-horizon measure.'),
'ROA change':('Did the business improve its profit relative to assets?', 'ROA rises from 6% to 8%: an increase of 2 percentage points.', 'A change can result from a change in profit or in the asset denominator.'),
'Debt ratio':('How much debt exists relative to total assets?', 'Debt $40 ÷ assets $100 = 40%.', 'Debt can finance useful investments but adds obligations. This ratio excludes non-debt liabilities.'),
'Current ratio':('Can near-term assets cover near-term obligations?', 'Current assets $30 ÷ current liabilities $20 = 1.5×.', 'Not all current assets can become cash quickly. Inventory-heavy firms need context.'),
'Cash conversion':('How much operating cash backs each dollar of reported profit?', 'Operating cash $12 ÷ net income $10 = 1.2×.', 'A ratio above one can reflect noncash costs or timing; this app requires positive profit.'),
'Revenue growth':('How quickly did sales change?', 'Revenue rises from $100 to $110: 10% growth.', 'Growing sales need not mean growing profit if costs grow faster.'),
'MS':('How consistent are margins or margin changes over many years?', 'A series such as 20%, 21%, 20%, 21% is more stable than 5%, 35%, 10%, 30%.', 'The book-specific measure requires a longer sequence than supplied; this example is a concept, not the book formula.'),
'MG':('How have margins grown over a long period?', 'A margin rising from 10% to 20% over several years illustrates sustained expansion.', 'Long-horizon growth needs comparable annual observations and a valid starting margin. The app does not calculate the book-specific measure.'),
'MaxMargin':('How can consistency and margin growth be studied together?', 'A classroom example might compare percentile scores of 80 for stability and 60 for growth.', 'The book-specific rank combines long-horizon measures. It is unavailable here, not replaced by a made-up score.'),
'Long-term profitability':('Does profitability persist across business cycles?', 'A company reporting positive operating profits every year differs from one with several loss years.', 'Five annual observations are too short for the intended book-specific long-horizon measure.'),
'E/P':('How much annual net profit corresponds to the historical equity value?', 'Net profit $10 ÷ market value $100 = 10%. This is the inverse of a positive 10× P/E.', 'Negative earnings yield indicates a net loss. It is not a promised return or dividend yield.'),
'Sales yield':('How much revenue corresponds to each dollar of market equity?', 'Revenue $120 ÷ market value $100 = 120%.', 'Sales are not earnings: this ratio cannot show whether the firm is profitable.'),
'EBITDA yield':('How much earnings before depreciation and amortization correspond to enterprise value?', 'EBIT $12 + depreciation/amortization $3 = $15; $15 ÷ enterprise value $120 = 12.5%.', 'EBITDA is not cash flow; it ignores working capital, capital spending and taxes. The app uses an approximation.')
}

# Explicitly named shorter-history classroom measures, not the book's 7-year models.
HISTORY_YEARS={'F-score':3,'M-score':2,'Quality checks':3,'Asset growth':2,'Revenue growth':2,'Margin growth':2,'ROA change':2}
for n in range(2,6):
    for suffix,label,desc,high,example in [
        ('average ROA','average return on assets','Arithmetic mean of annual net income / assets.',True,'Annual ROA of 6% and 10% averages 8%.'),
        ('average gross margin','average gross margin','Arithmetic mean of annual gross profit / sales.',True,'Annual gross margins of 30% and 40% average 35%.'),
        ('average STA','average scaled accruals','Arithmetic mean of annual (net income − operating cash flow) / assets.',False,'Annual accruals of 4% and −2% average 1%.'),
        ('average CFOA','average cash flow on assets','Arithmetic mean of annual operating cash flow / assets.',True,'Annual CFOA of 5% and 9% averages 7%.'),
        ('revenue CAGR','annualized revenue growth','Compound annual growth between first and last positive annual revenue observations.',True,'Revenue of $100 then $121 over two year-to-year intervals grows at 10% per year.'),
    ]+([('margin variability','gross margin variability','Population standard deviation of annual gross margin. Lower means more consistent margins.',False,'Margins of 20%, 20%, and 20% have zero variability; 10%, 20%, 30% vary more.')] if n>=3 else []):
        key=f'{n}Y {suffix}'
        M[key]=(f'{n}-year {label}','Multi-year measures',f'{desc} Requires {n} consecutive fiscal-year observations ending at the chosen year.',high,'%')
        LESSONS[key]=(f'What does this measure show over {n} financial years?',example,f'Requires all {n} annual values; no future years or missing-value estimates are used. Example numbers illustrate the concept, not necessarily the full {n}-year window. This is a shorter-history classroom measure, not the book-specific seven-year model.')
        HISTORY_YEARS[key]=n
