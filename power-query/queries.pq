// Create a text parameter named pDataFolder with the absolute path to this repository's data folder.
// CSV numeric values use a decimal point; specify source culture independently of report display culture.

// DimDate
let
    Source = Csv.Document(File.Contents(pDataFolder & "\\dim_date.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Headers, {{"DateKey", Int64.Type}, {"MonthStart", type date}, {"Year", Int64.Type}, {"Quarter", type text}, {"MonthNumber", Int64.Type}, {"MonthName", type text}, {"YearMonth", type text}}, "en-US")
in
    Types

// DimCustomer
let
    Source = Csv.Document(File.Contents(pDataFolder & "\\dim_customer.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Headers, {{"CustomerID", type text}, {"CustomerName", type text}, {"Segment", type text}, {"Industry", type text}, {"AcquisitionChannel", type text}, {"AcquisitionDate", type date}, {"InitialPlanID", type text}, {"RegionID", type text}}, "en-US")
in
    Types

// DimPlan
let
    Source = Csv.Document(File.Contents(pDataFolder & "\\dim_plan.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Headers, {{"PlanID", type text}, {"PlanName", type text}, {"BaseMRR", Currency.Type}, {"IncludedSeats", Int64.Type}, {"GrossMarginRate", Percentage.Type}, {"SupportTier", type text}}, "en-US")
in
    Types

// DimRegion
let
    Source = Csv.Document(File.Contents(pDataFolder & "\\dim_region.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Headers, {{"RegionID", type text}, {"Region", type text}, {"Country", type text}}, "en-US")
in
    Types

// FactMonthlyRevenue
let
    Source = Csv.Document(File.Contents(pDataFolder & "\\fact_monthly_revenue.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Headers, {
        {"DateKey", Int64.Type}, {"CustomerID", type text}, {"PlanID", type text}, {"RegionID", type text},
        {"BeginningMRR", Currency.Type}, {"NewMRR", Currency.Type}, {"ExpansionMRR", Currency.Type},
        {"ContractionMRR", Currency.Type}, {"ChurnMRR", Currency.Type}, {"EndingMRR", Currency.Type},
        {"RecognizedRevenue", Currency.Type}, {"HostingCost", Currency.Type}, {"SupportCost", Currency.Type},
        {"GrossProfit", Currency.Type}, {"SupportTickets", Int64.Type}, {"NPS", Int64.Type},
        {"IsActiveStart", Int64.Type}, {"IsNew", Int64.Type}, {"IsChurned", Int64.Type}, {"IsActiveEnd", Int64.Type}
    }, "en-US")
in
    Types

// FactMarketing
let
    Source = Csv.Document(File.Contents(pDataFolder & "\\fact_marketing.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Headers, {{"DateKey", Int64.Type}, {"Channel", type text}, {"Spend", Currency.Type}, {"Leads", Int64.Type}, {"SQLs", Int64.Type}, {"NewCustomers", Int64.Type}}, "en-US")
in
    Types

// Targets
let
    Source = Csv.Document(File.Contents(pDataFolder & "\\targets.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Headers, {{"DateKey", Int64.Type}, {"MRRTarget", Currency.Type}, {"NRRTarget", Percentage.Type}, {"LogoChurnTarget", Percentage.Type}, {"GrossMarginTarget", Percentage.Type}}, "en-US")
in
    Types
