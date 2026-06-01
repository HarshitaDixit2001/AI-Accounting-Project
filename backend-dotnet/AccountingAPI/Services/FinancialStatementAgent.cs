namespace AccountingAPI.Services;

public class FinancialStatementAgent
{
    public FinancialStatementResult GenerateStatements(FinancialStatementRequest request)
    {
        var revenue = 0m;
        var expenses = 0m;
        var operatingExpenses = 0m;
        var cogs = 0m;
        var investingFlows = 0m;
        var financingFlows = 0m;
        var cash = request.StartingCash;
        var accountsReceivable = request.OtherCurrentAssets;
        var fixedAssets = request.OtherNonCurrentAssets;
        var otherAssets = 0m;
        var shortTermLiabilities = request.OtherCurrentLiabilities;
        var longTermLiabilities = request.OtherNonCurrentLiabilities;
        var ownerEquity = request.OwnerCapital;

        foreach (var transaction in request.Transactions)
        {
            var amount = Math.Abs(transaction.Amount);

            switch (transaction.AccountType)
            {
                case FinancialAccountType.Revenue:
                    revenue += amount;
                    cash += amount;
                    break;
                case FinancialAccountType.Expense:
                    expenses += amount;
                    operatingExpenses += amount;
                    cash -= amount;
                    break;
                case FinancialAccountType.CostOfGoodsSold:
                    expenses += amount;
                    cogs += amount;
                    cash -= amount;
                    break;
                case FinancialAccountType.Asset:
                    fixedAssets += amount;
                    cash -= amount;
                    break;
                case FinancialAccountType.Liability:
                    shortTermLiabilities += amount;
                    cash += amount;
                    break;
                case FinancialAccountType.Equity:
                    ownerEquity += amount;
                    cash += amount;
                    break;
                case FinancialAccountType.Investing:
                    fixedAssets += amount;
                    investingFlows -= amount;
                    cash -= amount;
                    break;
                case FinancialAccountType.Financing:
                    longTermLiabilities += amount;
                    financingFlows += amount;
                    cash += amount;
                    break;
                case FinancialAccountType.Other:
                    otherAssets += amount;
                    cash -= amount;
                    break;
            }
        }

        var grossProfit = revenue - cogs;
        var netIncome = grossProfit - operatingExpenses;

        if (netIncome > 0 && ownerEquity == 0)
        {
            ownerEquity = netIncome;
        }

        var totalAssets = cash + accountsReceivable + fixedAssets + otherAssets;
        var totalLiabilities = shortTermLiabilities + longTermLiabilities;
        var totalEquity = ownerEquity + netIncome;

        var balanceSheet = new BalanceSheetSummary(
            TotalAssets: totalAssets,
            TotalLiabilities: totalLiabilities,
            TotalEquity: totalEquity,
            Cash: cash,
            AccountsReceivable: accountsReceivable,
            Inventory: 0m,
            FixedAssets: fixedAssets,
            OtherAssets: otherAssets,
            CurrentLiabilities: shortTermLiabilities,
            LongTermLiabilities: longTermLiabilities,
            OwnerEquity: ownerEquity);

        var incomeStatement = new IncomeStatementSummary(
            Revenue: revenue,
            CostOfGoodsSold: cogs,
            GrossProfit: grossProfit,
            OperatingExpenses: operatingExpenses,
            NetIncome: netIncome);

        var cashFlowStatement = new CashFlowStatementSummary(
            OperatingCashFlow: revenue - operatingExpenses,
            InvestingCashFlow: investingFlows,
            FinancingCashFlow: financingFlows,
            NetCashFlow: cash - request.StartingCash);

        return new FinancialStatementResult(balanceSheet, incomeStatement, cashFlowStatement);
    }
}
