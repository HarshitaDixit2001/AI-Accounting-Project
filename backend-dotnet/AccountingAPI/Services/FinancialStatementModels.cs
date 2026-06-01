namespace AccountingAPI.Services;

public enum FinancialAccountType
{
    Revenue,
    Expense,
    CostOfGoodsSold,
    Asset,
    Liability,
    Equity,
    Investing,
    Financing,
    Other
}

public record FinancialTransaction(
    string Description,
    decimal Amount,
    FinancialAccountType AccountType);

public enum ReviewStatus
{
    AutoApproved,
    NeedsCaReview,
    HighRisk
}

public record CompanyTransaction(
    DateOnly Date,
    string Description,
    decimal Amount,
    string? Counterparty = null,
    string? ReferenceNumber = null);

public record TransactionClassification(
    CompanyTransaction Transaction,
    string SuggestedLedger,
    FinancialAccountType AccountType,
    decimal Confidence,
    ReviewStatus ReviewStatus,
    string Reason,
    IReadOnlyList<string> Flags);

public record JournalLine(
    string Ledger,
    decimal Debit,
    decimal Credit);

public record JournalEntry(
    DateOnly Date,
    string Narration,
    IReadOnlyList<JournalLine> Lines,
    ReviewStatus ReviewStatus,
    string Reason);

public record AccountingAssistantRequest(
    string CompanyName,
    decimal StartingCash,
    IEnumerable<CompanyTransaction> Transactions,
    decimal OtherCurrentAssets = 0m,
    decimal OtherNonCurrentAssets = 0m,
    decimal OtherCurrentLiabilities = 0m,
    decimal OtherNonCurrentLiabilities = 0m,
    decimal OwnerCapital = 0m);

public record AccountingAssistantResult(
    string CompanyName,
    IReadOnlyList<TransactionClassification> Classifications,
    IReadOnlyList<JournalEntry> JournalEntries,
    FinancialStatementResult FinancialStatements,
    IReadOnlyList<string> CaReviewSummary);

public record FinancialStatementRequest(
    decimal StartingCash,
    IEnumerable<FinancialTransaction> Transactions,
    decimal OtherCurrentAssets = 0m,
    decimal OtherNonCurrentAssets = 0m,
    decimal OtherCurrentLiabilities = 0m,
    decimal OtherNonCurrentLiabilities = 0m,
    decimal OwnerCapital = 0m);

public record BalanceSheetSummary(
    decimal TotalAssets,
    decimal TotalLiabilities,
    decimal TotalEquity,
    decimal Cash,
    decimal AccountsReceivable,
    decimal Inventory,
    decimal FixedAssets,
    decimal OtherAssets,
    decimal CurrentLiabilities,
    decimal LongTermLiabilities,
    decimal OwnerEquity);

public record IncomeStatementSummary(
    decimal Revenue,
    decimal CostOfGoodsSold,
    decimal GrossProfit,
    decimal OperatingExpenses,
    decimal NetIncome);

public record CashFlowStatementSummary(
    decimal OperatingCashFlow,
    decimal InvestingCashFlow,
    decimal FinancingCashFlow,
    decimal NetCashFlow);

public record FinancialStatementResult(
    BalanceSheetSummary BalanceSheet,
    IncomeStatementSummary IncomeStatement,
    CashFlowStatementSummary CashFlowStatement);
