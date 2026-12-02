// Consulta "Clientes" — Power Query (M)
// Fuente única: data/processed/TelecomX_Data_clean.csv (generado por el notebook).
// Requiere el parámetro de texto RutaProyecto = carpeta raíz del repo, terminada en "\".
// Ejemplo: C:\Users\<usuario>\Documents\Proyectos\TelecomX_LATAM\

let
    Origen = Csv.Document(
        File.Contents(RutaProyecto & "data\processed\TelecomX_Data_clean.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(
        Encabezados,
        {
            {"tenure", Int64.Type},
            {"monthly_charges", Currency.Type},
            {"total_charges", Currency.Type},
            {"service_count", Int64.Type}
        },
        "en-US"   // el CSV usa punto decimal
    ),

    // Etiquetas en español, mismo mapeo que ETIQUETAS_ES del notebook
    Contrato = Table.AddColumn(Tipos, "Contrato", each
        if [contract] = "Month-to-month" then "Mes a mes"
        else if [contract] = "One year" then "Un año"
        else "Dos años", type text),
    ContratoOrden = Table.AddColumn(Contrato, "Contrato orden", each
        if [contract] = "Month-to-month" then 1
        else if [contract] = "One year" then 2 else 3, Int64.Type),

    Pago = Table.AddColumn(ContratoOrden, "Método de pago", each
        if [payment_method] = "Electronic check" then "Cheque electrónico"
        else if [payment_method] = "Mailed check" then "Cheque por correo"
        else if [payment_method] = "Bank transfer (automatic)" then "Transferencia (automática)"
        else "Tarjeta de crédito (automática)", type text),

    Internet = Table.AddColumn(Pago, "Internet", each
        if [internet_service] = "Fiber optic" then "Fibra óptica"
        else if [internet_service] = "DSL" then "DSL"
        else "Sin internet", type text),
    ConInternet = Table.AddColumn(Internet, "Con internet", each
        if [internet_service] = "No" then "No" else "Sí", type text),

    Antiguedad = Table.AddColumn(ConInternet, "Antigüedad", each [tenure_grupo] & " meses", type text),
    AntiguedadOrden = Table.AddColumn(Antiguedad, "Antigüedad orden", each
        if [tenure_grupo] = "0-11" then 1
        else if [tenure_grupo] = "12-23" then 2
        else if [tenure_grupo] = "24-47" then 3 else 4, Int64.Type),

    Genero = Table.AddColumn(AntiguedadOrden, "Género", each
        if [gender] = "Female" then "Femenino" else "Masculino", type text),
    Senior = Table.AddColumn(Genero, "Mayor de 65", each
        if [senior_citizen] = "Yes" then "Sí" else "No", type text),
    Pareja = Table.AddColumn(Senior, "Tiene pareja", each
        if [partner] = "Yes" then "Sí" else "No", type text),
    Evasion = Table.AddColumn(Pareja, "Abandonó", each
        if [churn] = "Yes" then "Sí" else "No", type text)
in
    Evasion
