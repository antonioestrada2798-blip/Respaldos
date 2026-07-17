# Patrones Epicor Kinetic — REST API & BAQ

## Índice
1. [Estructura de URLs en Epicor Kinetic](#1-estructura-de-urls)
2. [Configuración del cliente HTTP](#2-configuracion-del-cliente-http)
3. [Autenticación Basic Auth](#3-autenticacion-basic-auth)
4. [Autenticación por API Key](#4-autenticacion-por-api-key)
5. [Servicio genérico de Epicor](#5-servicio-generico-epicor)
6. [Consumir REST API OData](#6-consumir-rest-api-odata)
7. [Consumir BAQ como REST](#7-consumir-baq-como-rest)
8. [Mapeo de respuesta a modelos C#](#8-mapeo-de-respuesta)
9. [Integración en controlador MVC](#9-integracion-en-controlador-mvc)
10. [Manejo de errores de Epicor](#10-manejo-de-errores)
11. [Módulos y endpoints frecuentes](#11-modulos-frecuentes)

---

## 1. Estructura de URLs

```
# REST API (OData) — entidades estándar
https://{servidor}/api/v2/odata/{empresa}/{Endpoint}

# BAQ expuesto como REST
https://{servidor}/api/v2/efx/{empresa}/BaqSvc/{NombreBAQ}/Data

# Ejemplos reales:
https://epicor.miempresa.com/api/v2/odata/MiEmpresa/Erp.BO.CustomerSvc/Customers
https://epicor.miempresa.com/api/v2/efx/MiEmpresa/BaqSvc/MI-BAQ-CLIENTES/Data
```

---

## 2. Configuración del cliente HTTP

### En `Program.cs` o `Startup.cs`
```csharp
// Registrar el HttpClient para Epicor (con BaseAddress y timeout)
builder.Services.AddHttpClient("EpicorClient", client =>
{
    client.BaseAddress = new Uri(builder.Configuration["Epicor:BaseUrl"]!);
    client.Timeout = TimeSpan.FromSeconds(30);
    client.DefaultRequestHeaders.Accept.Add(
        new MediaTypeWithQualityHeaderValue("application/json"));
});

// Registrar el servicio que encapsula las llamadas
builder.Services.AddScoped<IEpicorApiService, EpicorApiService>();
```

### En `appsettings.json`
```json
{
  "Epicor": {
    "BaseUrl": "https://epicor.miempresa.com/",
    "Empresa": "MiEmpresa",
    "Usuario": "api_user",
    "Password": "mi_password_seguro",
    "ApiKey": "mi-api-key-aqui"
  }
}
```

---

## 3. Autenticación Basic Auth

```csharp
// Genera el header Authorization: Basic base64(usuario:password)
private static string GenerarBasicAuth(string usuario, string password)
{
    var credenciales = $"{usuario}:{password}";
    var bytes = Encoding.UTF8.GetBytes(credenciales);
    return "Basic " + Convert.ToBase64String(bytes);
}

// Aplicar en cada petición
client.DefaultRequestHeaders.Authorization =
    new AuthenticationHeaderValue("Basic",
        Convert.ToBase64String(Encoding.UTF8.GetBytes($"{usuario}:{password}")));
```

---

## 4. Autenticación por API Key

```csharp
// Epicor soporta el header X-API-Key en versiones configuradas para ello
client.DefaultRequestHeaders.Add("X-API-Key", apiKey);
```

---

## 5. Servicio genérico de Epicor

### Interfaz
```csharp
public interface IEpicorApiService
{
    Task<T?> GetAsync<T>(string endpoint);
    Task<T?> GetBaqAsync<T>(string nombreBaq, string? filtroOdata = null);
    Task<HttpResponseMessage> PostAsync<T>(string endpoint, T body);
    Task<HttpResponseMessage> PatchAsync<T>(string endpoint, T body);
    Task<HttpResponseMessage> DeleteAsync(string endpoint);
}
```

### Implementación
```csharp
public class EpicorApiService : IEpicorApiService
{
    private readonly HttpClient _client;
    private readonly IConfiguration _config;
    private readonly JsonSerializerOptions _jsonOptions;

    public EpicorApiService(IHttpClientFactory factory, IConfiguration config)
    {
        _client = factory.CreateClient("EpicorClient");
        _config = config;
        _jsonOptions = new JsonSerializerOptions
        {
            PropertyNameCaseInsensitive = true
        };

        // Aplicar autenticación según configuración
        ConfigurarAutenticacion();
    }

    private void ConfigurarAutenticacion()
    {
        var apiKey = _config["Epicor:ApiKey"];

        if (!string.IsNullOrEmpty(apiKey))
        {
            // Preferir API Key si está configurada
            _client.DefaultRequestHeaders.Add("X-API-Key", apiKey);
        }
        else
        {
            // Fallback a Basic Auth
            var usuario = _config["Epicor:Usuario"]!;
            var password = _config["Epicor:Password"]!;
            var credenciales = Convert.ToBase64String(Encoding.UTF8.GetBytes($"{usuario}:{password}"));
            _client.DefaultRequestHeaders.Authorization =
                new AuthenticationHeaderValue("Basic", credenciales);
        }
    }

    /// <summary>Obtiene datos de un endpoint OData de Epicor</summary>
    public async Task<T?> GetAsync<T>(string endpoint)
    {
        var empresa = _config["Epicor:Empresa"];
        var url = $"api/v2/odata/{empresa}/{endpoint}";

        var respuesta = await _client.GetAsync(url);
        respuesta.EnsureSuccessStatusCode();

        var json = await respuesta.Content.ReadAsStringAsync();
        return JsonSerializer.Deserialize<T>(json, _jsonOptions);
    }

    /// <summary>Obtiene datos de un BAQ expuesto como REST</summary>
    public async Task<T?> GetBaqAsync<T>(string nombreBaq, string? filtroOdata = null)
    {
        var empresa = _config["Epicor:Empresa"];
        var url = $"api/v2/efx/{empresa}/BaqSvc/{nombreBaq}/Data";

        if (!string.IsNullOrEmpty(filtroOdata))
            url += $"?{filtroOdata}";

        var respuesta = await _client.GetAsync(url);
        respuesta.EnsureSuccessStatusCode();

        var json = await respuesta.Content.ReadAsStringAsync();
        return JsonSerializer.Deserialize<T>(json, _jsonOptions);
    }

    /// <summary>Crea un registro en Epicor (POST)</summary>
    public async Task<HttpResponseMessage> PostAsync<T>(string endpoint, T body)
    {
        var empresa = _config["Epicor:Empresa"];
        var url = $"api/v2/odata/{empresa}/{endpoint}";

        var contenido = new StringContent(
            JsonSerializer.Serialize(body),
            Encoding.UTF8,
            "application/json");

        return await _client.PostAsync(url, contenido);
    }

    /// <summary>Actualiza parcialmente un registro en Epicor (PATCH)</summary>
    public async Task<HttpResponseMessage> PatchAsync<T>(string endpoint, T body)
    {
        var empresa = _config["Epicor:Empresa"];
        var url = $"api/v2/odata/{empresa}/{endpoint}";

        var contenido = new StringContent(
            JsonSerializer.Serialize(body),
            Encoding.UTF8,
            "application/json");

        var request = new HttpRequestMessage(new HttpMethod("PATCH"), url)
        {
            Content = contenido
        };
        return await _client.SendAsync(request);
    }

    /// <summary>Elimina un registro en Epicor (DELETE)</summary>
    public async Task<HttpResponseMessage> DeleteAsync(string endpoint)
    {
        var empresa = _config["Epicor:Empresa"];
        var url = $"api/v2/odata/{empresa}/{endpoint}";
        return await _client.DeleteAsync(url);
    }
}
```

---

## 6. Consumir REST API OData

### Obtener lista (GET con filtro OData)
```csharp
// Estructura de respuesta OData de Epicor
public class ODataResponse<T>
{
    [JsonPropertyName("value")]
    public List<T> Value { get; set; } = new();

    [JsonPropertyName("@odata.count")]
    public int? Count { get; set; }
}

// Uso — obtener clientes activos con filtro
var endpoint = "Erp.BO.CustomerSvc/Customers?$filter=Inactive eq false&$select=CustNum,Name,CustID&$top=100";
var resultado = await _epicorService.GetAsync<ODataResponse<ClienteEpicor>>(endpoint);
var clientes = resultado?.Value ?? new();
```

### Obtener un registro por clave (GET by key)
```csharp
// Epicor usa clave compuesta en la URL: (Company='MiEmpresa',CustNum=1234)
var endpoint = $"Erp.BO.CustomerSvc/Customers(Company='MiEmpresa',CustNum={custNum})";
var resultado = await _epicorService.GetAsync<ClienteEpicor>(endpoint);
```

### Crear un registro (POST)
```csharp
var nuevoCliente = new
{
    CustID = "CLI001",
    Name = "Mi Cliente S.A.",
    CurrencyCode = "MXN"
};

var respuesta = await _epicorService.PostAsync("Erp.BO.CustomerSvc/Customers", nuevoCliente);
if (!respuesta.IsSuccessStatusCode)
{
    var error = await respuesta.Content.ReadAsStringAsync();
    throw new Exception($"Error al crear cliente en Epicor: {error}");
}
```

### Actualizar un registro (PATCH)
```csharp
var actualizacion = new { Name = "Nuevo Nombre S.A." };
var endpoint = $"Erp.BO.CustomerSvc/Customers(Company='MiEmpresa',CustNum={custNum})";
var respuesta = await _epicorService.PatchAsync(endpoint, actualizacion);
```

---

## 7. Consumir BAQ como REST

Los BAQ (Business Activity Queries) configurados en Epicor Kinetic se exponen automáticamente como endpoints REST.

```csharp
// Estructura de respuesta de un BAQ
public class BaqResponse<T>
{
    [JsonPropertyName("value")]
    public List<T> Value { get; set; } = new();
}

// Obtener datos de un BAQ sin filtro
var datos = await _epicorService.GetBaqAsync<BaqResponse<MiModeloBaq>>("MI-BAQ-VENTAS");

// Obtener con filtro OData sobre los campos del BAQ
var filtro = "$filter=OrderHed_OrderNum eq 12345&$orderby=OrderHed_OrderDate desc";
var datos = await _epicorService.GetBaqAsync<BaqResponse<OrdenBaq>>("MI-BAQ-ORDENES", filtro);

// Obtener con múltiples filtros
var filtro = "$filter=Customer_CustID eq 'CLI001' and OrderHed_OpenOrder eq true&$top=50";
```

---

## 8. Mapeo de respuesta

### Modelos de ejemplo para entidades frecuentes

```csharp
// Cliente
public class ClienteEpicor
{
    [JsonPropertyName("CustNum")]   public int CustNum { get; set; }
    [JsonPropertyName("CustID")]    public string CustID { get; set; } = string.Empty;
    [JsonPropertyName("Name")]      public string Name { get; set; } = string.Empty;
    [JsonPropertyName("Address1")]  public string Address1 { get; set; } = string.Empty;
    [JsonPropertyName("City")]      public string City { get; set; } = string.Empty;
    [JsonPropertyName("Country")]   public string Country { get; set; } = string.Empty;
    [JsonPropertyName("Inactive")]  public bool Inactive { get; set; }
}

// Orden de Venta (cabecera)
public class OrdenVentaEpicor
{
    [JsonPropertyName("OrderNum")]      public int OrderNum { get; set; }
    [JsonPropertyName("CustNum")]       public int CustNum { get; set; }
    [JsonPropertyName("OrderDate")]     public DateTime OrderDate { get; set; }
    [JsonPropertyName("OpenOrder")]     public bool OpenOrder { get; set; }
    [JsonPropertyName("DocTotalCharges")] public decimal DocTotalCharges { get; set; }
    [JsonPropertyName("CurrencyCode")]  public string CurrencyCode { get; set; } = string.Empty;
}

// Parte / Artículo de inventario
public class PartEpicor
{
    [JsonPropertyName("PartNum")]       public string PartNum { get; set; } = string.Empty;
    [JsonPropertyName("PartDescription")] public string PartDescription { get; set; } = string.Empty;
    [JsonPropertyName("UnitPrice")]     public decimal UnitPrice { get; set; }
    [JsonPropertyName("InActive")]      public bool InActive { get; set; }
    [JsonPropertyName("ClassID")]       public string ClassID { get; set; } = string.Empty;
}

// Modelo genérico para BAQ (los campos dependen del BAQ)
public class ResultadoBaqGenerico
{
    // Agregar propiedades con el nombre exacto de las columnas del BAQ
    // Ej: "OrderHed_OrderNum", "Customer_Name", etc. (reemplazar _ por el nombre real)
    [JsonPropertyName("Calculated_MiCampo")] public string MiCampo { get; set; } = string.Empty;
}
```

---

## 9. Integración en controlador MVC

```csharp
public class ClientesEpicorController : Controller
{
    private readonly IEpicorApiService _epicor;

    public ClientesEpicorController(IEpicorApiService epicor)
    {
        _epicor = epicor;
    }

    // GET: /ClientesEpicor — Listado desde Epicor
    public async Task<IActionResult> Index()
    {
        try
        {
            var endpoint = "Erp.BO.CustomerSvc/Customers?$filter=Inactive eq false&$select=CustNum,CustID,Name,City&$top=200";
            var resultado = await _epicor.GetAsync<ODataResponse<ClienteEpicor>>(endpoint);
            return View(resultado?.Value ?? new());
        }
        catch (Exception ex)
        {
            TempData["Error"] = $"Error al consultar Epicor: {ex.Message}";
            return View(new List<ClienteEpicor>());
        }
    }

    // GET JSON para DataTables (AJAX)
    public async Task<IActionResult> ObtenerClientesJson()
    {
        var endpoint = "Erp.BO.CustomerSvc/Customers?$filter=Inactive eq false&$select=CustNum,CustID,Name,City";
        var resultado = await _epicor.GetAsync<ODataResponse<ClienteEpicor>>(endpoint);
        return Json(new { data = resultado?.Value ?? new() });
    }

    // GET: Datos de un BAQ personalizado
    public async Task<IActionResult> ReporteVentas(DateTime fechaInicio, DateTime fechaFin)
    {
        var filtro = $"$filter=OrderHed_OrderDate ge {fechaInicio:yyyy-MM-dd} and OrderHed_OrderDate le {fechaFin:yyyy-MM-dd}";
        var resultado = await _epicor.GetBaqAsync<BaqResponse<OrdenVentaEpicor>>("BAQ-REPORTE-VENTAS", filtro);
        return View(resultado?.Value ?? new());
    }
}
```

---

## 10. Manejo de errores

Epicor devuelve errores en formato JSON con esta estructura:
```json
{
  "ErrorMessage": "Descripción del error",
  "ErrorType": "Validation",
  "Details": "..."
}
```

```csharp
// Clase para deserializar errores de Epicor
public class EpicorError
{
    [JsonPropertyName("ErrorMessage")] public string ErrorMessage { get; set; } = string.Empty;
    [JsonPropertyName("ErrorType")]    public string ErrorType { get; set; } = string.Empty;
}

// Extensión para leer el error de Epicor
public static async Task<string> LeerErrorEpicor(this HttpResponseMessage respuesta)
{
    var json = await respuesta.Content.ReadAsStringAsync();
    try
    {
        var error = JsonSerializer.Deserialize<EpicorError>(json,
            new JsonSerializerOptions { PropertyNameCaseInsensitive = true });
        return error?.ErrorMessage ?? json;
    }
    catch
    {
        return json; // Retorna el JSON crudo si no se puede deserializar
    }
}

// Uso en controlador
var respuesta = await _epicor.PostAsync("Erp.BO.CustomerSvc/Customers", modelo);
if (!respuesta.IsSuccessStatusCode)
{
    var mensajeError = await respuesta.LeerErrorEpicor();
    return Json(new { exito = false, mensaje = mensajeError });
}
```

---

## 11. Módulos y endpoints frecuentes

| Módulo | Endpoint OData | Operaciones comunes |
|--------|---------------|---------------------|
| Clientes | `Erp.BO.CustomerSvc/Customers` | GET, POST, PATCH |
| Órdenes de Venta | `Erp.BO.SalesOrderSvc/OrderHeds` | GET, POST |
| Detalle Orden | `Erp.BO.SalesOrderSvc/OrderDtls` | GET, POST, PATCH |
| Artículos/Partes | `Erp.BO.PartSvc/Parts` | GET |
| Órdenes de Compra | `Erp.BO.POSvc/POHeaders` | GET, POST |
| Proveedores | `Erp.BO.VendorSvc/Vendors` | GET |
| Inventario (Qty) | `Erp.BO.GetPartXRefInfoSvc` | GET |
| Facturas | `Erp.BO.ARInvoiceSvc/InvcHeads` | GET |
| Empleados | `Erp.BO.EmpBasicSvc/EmpBasics` | GET |
| Cuentas Contables | `Erp.BO.GLAccountSvc/GLAccounts` | GET |

**Filtros OData comunes en Epicor:**
```
# Filtro por campo
$filter=CustID eq 'CLI001'

# Filtro por fecha
$filter=OrderDate ge 2024-01-01T00:00:00Z

# Múltiples condiciones
$filter=Inactive eq false and Country eq 'MX'

# Seleccionar campos específicos (mejora performance)
$select=CustNum,CustID,Name,City

# Ordenar resultados
$orderby=Name asc

# Limitar registros
$top=100

# Combinar todo
$filter=Inactive eq false&$select=CustNum,Name&$orderby=Name asc&$top=50
```
