namespace AccountingAPI.Services;

public class AccountingAssistantAgent(FinancialStatementAgent financialStatementAgent)
{
    private static readonly Dictionary<string, (string Ledger, FinancialAccountType AccountType, decimal Confidence)> LedgerRules = new(StringComparer.OrdinalIgnoreCase)
    {
        ["sale"] = ("Sales Revenue", FinancialAccountType.Revenue, 0.92m),
        ["invoice"] = ("Sales Revenue", FinancialAccountType.Revenue, 0.82m),
        ["revenue"] = ("Sales Revenue", FinancialAccountType.Revenue, 0.92m),
        ["cogs"] = ("Cost of Goods Sold", FinancialAccountType.CostOfGoodsSold, 0.91m),
        ["cost of goods"] = ("Cost of Goods Sold", FinancialAccountType.CostOfGoodsSold, 0.91m),
        ["purchase"] = ("Purchases", FinancialAccountType.CostOfGoodsSold, 0.78m),
        ["salary"] = ("Salary Expense", FinancialAccountType.Expense, 0.9m),
        ["rent"] = ("Rent Expense", FinancialAccountType.Expense, 0.9m),
        ["electricity"] = ("Utilities Expense", FinancialAccountType.Expense, 0.86m),
        ["internet"] = ("Internet Expense", FinancialAccountType.Expense, 0.86m),
        ["software"] = ("Software Subscription Expense", FinancialAccountType.Expense, 0.84m),
        ["aws"] = ("Cloud Hosting Expense", FinancialAccountType.Expense, 0.88m),
        ["google"] = ("Software Subscription Expense", FinancialAccountType.Expense, 0.78m),
        ["equipment"] = ("Plant and Equipment", FinancialAccountType.Asset, 0.86m),
        ["laptop purchased"] = ("Computer Equipment", FinancialAccountType.Asset, 0.9m),
        ["laptop"] = ("Computer Equipment", FinancialAccountType.Asset, 0.84m),
        ["loan"] = ("Loan Payable", FinancialAccountType.Financing, 0.82m),
        ["capital"] = ("Owner Capital", FinancialAccountType.Equity, 0.86m),
        ["gst"] = ("GST Payable / Receivable", FinancialAccountType.Liability, 0.72m),
        ["tds"] = ("TDS Payable / Receivable", FinancialAccountType.Liability, 0.72m)
    };

    public AccountingAssistantResult ProcessCompanyData(AccountingAssistantRequest request)
    {
        var classifications = request.Transactions
            .Select(ClassifyTransaction)
            .ToList();

        var journalEntries = classifications
            .Select(CreateJournalEntry)
            .ToList();

        var statementRequest = new FinancialStatementRequest(
            request.StartingCash,
            classifications.Select(classification => new FinancialTransaction(
                classification.Transaction.Description,
                classification.Transaction.Amount,
                classification.AccountType)),
            request.OtherCurrentAssets,
            request.OtherNonCurrentAssets,
            request.OtherCurrentLiabilities,
            request.OtherNonCurrentLiabilities,
            request.OwnerCapital);

        var statements = financialStatementAgent.GenerateStatements(statementRequest);
        var caReviewSummary = BuildCaReviewSummary(classifications, statements);

        return new AccountingAssistantResult(
            request.CompanyName,
            classifications,
            journalEntries,
            statements,
            caReviewSummary);
    }

    public TransactionClassification ClassifyTransaction(CompanyTransaction transaction)
    {
        var searchableText = $"{transaction.Description} {transaction.Counterparty}".Trim();
        var matchedRule = LedgerRules
            .Where(rule => searchableText.Contains(rule.Key, StringComparison.OrdinalIgnoreCase))
            .OrderByDescending(rule => rule.Key.Length)
            .FirstOrDefault();

        var suggestedLedger = matchedRule.Value.Ledger ?? "Suspense Account";
        var accountType = matchedRule.Value.Ledger is null ? FinancialAccountType.Other : matchedRule.Value.AccountType;
        var confidence = matchedRule.Value.Confidence;

        if (matchedRule.Value.Ledger is null)
        {
            confidence = 0.35m;
        }

        var flags = BuildTransactionFlags(transaction, confidence, accountType);
        var reviewStatus = GetReviewStatus(confidence, flags);
        var reason = matchedRule.Value.Ledger is null
            ? "No strong ledger rule matched this transaction, so it is parked in Suspense Account for CA review."
            : $"Matched accounting pattern '{matchedRule.Key}' and suggested ledger '{suggestedLedger}'.";

        return new TransactionClassification(
            transaction,
            suggestedLedger,
            accountType,
            confidence,
            reviewStatus,
            reason,
            flags);
    }

    private static JournalEntry CreateJournalEntry(TransactionClassification classification)
    {
        var transaction = classification.Transaction;
        var amount = Math.Abs(transaction.Amount);
        var cashLedger = "Bank / Cash";
        var targetLedger = classification.SuggestedLedger;
        var moneyComingIn = transaction.Amount >= 0;

        var lines = classification.AccountType switch
        {
            FinancialAccountType.Revenue => new[]
            {
                new JournalLine(cashLedger, amount, 0m),
                new JournalLine(targetLedger, 0m, amount)
            },
            FinancialAccountType.Liability or FinancialAccountType.Equity or FinancialAccountType.Financing when moneyComingIn => new[]
            {
                new JournalLine(cashLedger, amount, 0m),
                new JournalLine(targetLedger, 0m, amount)
            },
            FinancialAccountType.Asset or FinancialAccountType.Expense or FinancialAccountType.CostOfGoodsSold or FinancialAccountType.Investing => new[]
            {
                new JournalLine(targetLedger, amount, 0m),
                new JournalLine(cashLedger, 0m, amount)
            },
            _ when moneyComingIn => new[]
            {
                new JournalLine(cashLedger, amount, 0m),
                new JournalLine(targetLedger, 0m, amount)
            },
            _ => new[]
            {
                new JournalLine(targetLedger, amount, 0m),
                new JournalLine(cashLedger, 0m, amount)
            }
        };

        return new JournalEntry(
            transaction.Date,
            transaction.Description,
            lines,
            classification.ReviewStatus,
            classification.Reason);
    }

    private static List<string> BuildTransactionFlags(CompanyTransaction transaction, decimal confidence, FinancialAccountType accountType)
    {
        var flags = new List<string>();

        if (confidence < 0.7m)
        {
            flags.Add("Low confidence classification");
        }

        if (string.IsNullOrWhiteSpace(transaction.ReferenceNumber))
        {
            flags.Add("Missing invoice/reference number");
        }

        if (Math.Abs(transaction.Amount) >= 100000m)
        {
            flags.Add("High value transaction");
        }

        if (accountType is FinancialAccountType.Other)
        {
            flags.Add("Needs ledger mapping");
        }

        if (transaction.Description.Contains("cash", StringComparison.OrdinalIgnoreCase)
            && Math.Abs(transaction.Amount) >= 20000m)
        {
            flags.Add("Large cash transaction");
        }

        return flags;
    }

    private static ReviewStatus GetReviewStatus(decimal confidence, IReadOnlyCollection<string> flags)
    {
        if (flags.Any(flag => flag.Contains("High value", StringComparison.OrdinalIgnoreCase)
            || flag.Contains("Large cash", StringComparison.OrdinalIgnoreCase)))
        {
            return ReviewStatus.HighRisk;
        }

        return confidence < 0.75m || flags.Count > 0
            ? ReviewStatus.NeedsCaReview
            : ReviewStatus.AutoApproved;
    }

    private static List<string> BuildCaReviewSummary(
        IReadOnlyList<TransactionClassification> classifications,
        FinancialStatementResult statements)
    {
        var summary = new List<string>();
        var reviewCount = classifications.Count(item => item.ReviewStatus is ReviewStatus.NeedsCaReview);
        var highRiskCount = classifications.Count(item => item.ReviewStatus is ReviewStatus.HighRisk);

        summary.Add($"{classifications.Count} transactions processed.");
        summary.Add($"{classifications.Count(item => item.ReviewStatus is ReviewStatus.AutoApproved)} transactions auto-approved.");
        summary.Add($"{reviewCount} transactions need CA review.");
        summary.Add($"{highRiskCount} transactions marked high risk.");

        if (statements.BalanceSheet.TotalAssets != statements.BalanceSheet.TotalLiabilities + statements.BalanceSheet.TotalEquity)
        {
            summary.Add("Balance sheet is not balanced yet. Review opening balances, liabilities, capital, and suspense entries.");
        }

        if (statements.IncomeStatement.NetIncome < 0)
        {
            summary.Add("Company shows a net loss for the uploaded transactions.");
        }

        return summary;
    }
}
