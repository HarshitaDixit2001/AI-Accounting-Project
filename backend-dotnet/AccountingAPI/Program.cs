using AccountingAPI.Services;
using System.Text.Json.Serialization;

var contentRootPath = ResolveContentRootPath();
var frontendPath = Path.GetFullPath(Path.Combine(contentRootPath, "..", "..", "frontend"));
var builder = WebApplication.CreateBuilder(new WebApplicationOptions
{
    Args = args,
    ContentRootPath = contentRootPath,
    WebRootPath = frontendPath
});

// Add services to the container.       
builder.Services.ConfigureHttpJsonOptions(options =>
{
    options.SerializerOptions.Converters.Add(new JsonStringEnumConverter());
});

builder.Services.AddOpenApi();
builder.Services.AddSingleton<FinancialStatementAgent>();
builder.Services.AddSingleton<AccountingAssistantAgent>();

var app = builder.Build();

if (app.Environment.IsDevelopment())
{
    app.MapOpenApi();
}

app.UseDefaultFiles();
app.UseStaticFiles();

app.MapGet("/api", () => Results.Ok(new
{
    Name = "AI Accounting API",
    Description = "Backend prototype for an AI CA assistant.",
    TryTheseEndpoints = new[]
    {
        "GET /api/accounting-assistant/sample",
        "POST /api/accounting-assistant/classify",
        "POST /api/accounting-assistant/process",
        "GET /api/financial-statements/sample",
        "POST /api/financial-statements"
    }
}));

app.MapPost("/api/financial-statements", (FinancialStatementRequest request, FinancialStatementAgent agent) =>
{
    var result = agent.GenerateStatements(request);
    return Results.Ok(result);
})
.WithName("GenerateFinancialStatements")
.WithOpenApi();

app.MapPost("/api/accounting-assistant/process", (AccountingAssistantRequest request, AccountingAssistantAgent agent) =>
{
    var result = agent.ProcessCompanyData(request);
    return Results.Ok(result);
})
.WithName("ProcessCompanyAccountingData")
.WithOpenApi();

app.MapPost("/api/accounting-assistant/classify", (CompanyTransaction transaction, AccountingAssistantAgent agent) =>
{
    var result = agent.ClassifyTransaction(transaction);
    return Results.Ok(result);
})
.WithName("ClassifyTransaction")
.WithOpenApi();

app.MapGet("/api/accounting-assistant/sample", () =>
{
    var sample = new AccountingAssistantRequest(
        CompanyName: "Demo Trading Pvt Ltd",
        StartingCash: 250000m,
        Transactions: new[]
        {
            new CompanyTransaction(new DateOnly(2026, 4, 1), "Owner capital introduced", 300000m, "Owner", "CAP-001"),
            new CompanyTransaction(new DateOnly(2026, 4, 3), "Product sale invoice to ABC Retail", 185000m, "ABC Retail", "INV-001"),
            new CompanyTransaction(new DateOnly(2026, 4, 5), "Purchase of goods from Global Traders", -72000m, "Global Traders", "PUR-014"),
            new CompanyTransaction(new DateOnly(2026, 4, 7), "Office rent paid", -28000m, "City Workspace", "RENT-APR"),
            new CompanyTransaction(new DateOnly(2026, 4, 9), "AWS cloud hosting charges", -6500m, "Amazon Web Services", "AWS-APR"),
            new CompanyTransaction(new DateOnly(2026, 4, 12), "Laptop purchased for accounts team", -82000m, "Tech Store", "FA-007"),
            new CompanyTransaction(new DateOnly(2026, 4, 15), "Cash withdrawal for miscellaneous expenses", -25000m, "Bank", null),
            new CompanyTransaction(new DateOnly(2026, 4, 20), "Business loan received", 500000m, "HDFC Bank", "LN-2026-01"),
            new CompanyTransaction(new DateOnly(2026, 4, 24), "Unknown payment", -12500m, null, null)
        },
        OtherCurrentAssets: 50000m,
        OtherNonCurrentAssets: 150000m,
        OtherCurrentLiabilities: 40000m,
        OtherNonCurrentLiabilities: 0m,
        OwnerCapital: 410000m);

    return Results.Ok(sample);
})
.WithName("GetAccountingAssistantSample");

app.MapGet("/api/financial-statements/sample", () =>
{
    var sample = new FinancialStatementRequest(
        StartingCash: 100000m,
        Transactions: new[]
        {
            new FinancialTransaction("Product sales", 150000m, FinancialAccountType.Revenue),
            new FinancialTransaction("Cost of goods sold", 60000m, FinancialAccountType.CostOfGoodsSold),
            new FinancialTransaction("Operating expenses", 35000m, FinancialAccountType.Expense),
            new FinancialTransaction("New equipment purchase", 20000m, FinancialAccountType.Investing),
            new FinancialTransaction("Loan proceeds", 50000m, FinancialAccountType.Financing)
        },
        OtherCurrentAssets: 20000m,
        OtherNonCurrentAssets: 40000m,
        OtherCurrentLiabilities: 15000m,
        OtherNonCurrentLiabilities: 30000m,
        OwnerCapital: 50000m);

    return Results.Ok(sample);
})
.WithName("GetFinancialStatementSample");

app.Run();

static string ResolveContentRootPath()
{
    var currentDirectory = Directory.GetCurrentDirectory();
    var buildOutputProjectDirectory = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "..", "..", ".."));

    if (File.Exists(Path.Combine(currentDirectory, "AccountingAPI.csproj")))
    {
        return currentDirectory;
    }

    if (File.Exists(Path.Combine(buildOutputProjectDirectory, "AccountingAPI.csproj")))
    {
        return buildOutputProjectDirectory;
    }

    return currentDirectory;
}
