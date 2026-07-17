# Referencia — Integración Epicor Kinetic (REST v2)

> Material de referencia para la skill `aspnet-enterprise-dev`. Se carga **solo**
> cuando se trabaja la integración con Epicor, para no ocupar contexto en cada sesión.

## Configuración (sección `Epicor`)

La conexión se enlaza desde la sección `"Epicor"` de `appsettings.json` /
user-secrets hacia `EpicorOptions`.

```json
{
  "Epicor": {
    "BaseUrl": "https://EpicorServer/ERP102700",
    "Company": "EPIC06",
    "Plant": "MfgSys",
    "ApiKey": "",
    "ServiceUser": "",
    "ServicePassword": "",
    "ValidateServerCertificate": true
  }
}
```

> ⚠️ **Secretos:** `ApiKey`, `ServiceUser` y `ServicePassword` **no** se commitean.
> Van a user-secrets (`dotnet user-secrets set "Epicor:ApiKey" "..."`) o a variables
> de entorno. En `appsettings.json` deben quedar vacíos.

## Clase de opciones (patrón a seguir)

`Options/EpicorOptions.cs` — patrón `IOptions<T>`, no una clase de settings suelta:

```csharp
public sealed class EpicorOptions
{
    public const string SectionName = "Epicor";

    public string BaseUrl { get; set; } = string.Empty;
    public string Company { get; set; } = string.Empty;
    public string Plant { get; set; } = "MfgSys";
    public string ApiKey { get; set; } = string.Empty;
    public string ServiceUser { get; set; } = string.Empty;
    public string ServicePassword { get; set; } = string.Empty;

    // En producción debe ser true; false solo para servidores de prueba
    // con certificado autofirmado.
    public bool ValidateServerCertificate { get; set; } = true;
}
```

## Cableado en `Program.cs` (patrón a seguir)

```csharp
// Enlaza la sección "Epicor".
builder.Services.Configure<EpicorOptions>(
    builder.Configuration.GetSection(EpicorOptions.SectionName));

// HttpClient tipado para el cliente de Epicor.
builder.Services.AddHttpClient<EpicorClient>()
    .ConfigurePrimaryHttpMessageHandler(sp =>
    {
        var opt = sp.GetRequiredService<IOptions<EpicorOptions>>().Value;
        var handler = new HttpClientHandler();
        // Bypass de TLS SOLO en servidores de prueba autofirmados.
        if (!opt.ValidateServerCertificate)
            handler.ServerCertificateCustomValidationCallback = (_, _, _, _) => true;
        return handler;
    });
```

Usar siempre `HttpClient` + `IHttpClientFactory` + `System.Text.Json`. Crear
servicios reutilizables (p. ej. `EpicorClient`) en `Services/`.

## Estructura base de endpoints

| Tipo | Plantilla |
| --- | --- |
| Business Objects | `{BaseUrl}/api/v2/odata/{Company}/Erp.BO.{BusinessObject}Svc` |
| BAQ REST | `{BaseUrl}/api/v2/odata/{Company}/BaqSvc/{NombreBAQ}/Data` |
| Dynamic Query | `{BaseUrl}/api/v2/odata/{Company}/Ice.BO.DynamicQuerySvc` |
| User Defined Tables | `{BaseUrl}/api/v2/odata/{Company}/Ice.BO.UD01Svc` … `UD100Svc` |

Ejemplos de Business Objects: `Erp.BO.CustomerSvc`, `Erp.BO.PartSvc`,
`Erp.BO.SalesOrderSvc`, `Erp.BO.JobEntrySvc`, `Erp.BO.LaborSvc`.

## Autenticación

- **API Key:** header `X-API-Key`.
- **Basic Auth:** header `Authorization: Basic {base64(user:password)}`.

Métodos REST: `GET` (consultas), `POST` (crear / invocar métodos BO),
`PATCH`/`PUT` (actualizar), `DELETE` (eliminar). BAQ REST para consultas,
dashboards y reportes.
