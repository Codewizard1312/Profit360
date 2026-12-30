// Change ProjectRoot to the extracted folder; all records are synthetic.
let
    ProjectRoot = "C:\Profit360",
    Source = Csv.Document(File.Contents(ProjectRoot & "\data\processed\monthly.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Converted = Table.TransformColumnTypes(Headers,{{"period", type text},{"year", Int64.Type},{"month", Int64.Type},{"revenue", type number},{"operating_profit", type number},{"cogs",type number},{"overhead",type number}})
in
    Converted
