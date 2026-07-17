# Referencia — Convenciones de código (.NET enterprise)

> Material de referencia para la skill `aspnet-enterprise-dev`. Patrones concretos que
> siguen los desarrollos de Películas Útiles en ASP.NET Core 8. Tomado de los estándares
> globales y del código real de MesWeb.

## Naming e idioma

- **Nombres** (clases, métodos, propiedades, variables): inglés, PascalCase para tipos/métodos/propiedades, camelCase para locales/parámetros, `_camelCase` para campos privados.
- **Comentarios:** español, explicando el *porqué* (no el *qué* obvio).
- Sufijos por rol: `*Controller`, `*Service`, `*Options`, `*Client`, `*ViewModel`, `*Dto`.

## Estructura por responsabilidad

| Carpeta | Contiene |
| --- | --- |
| `Controllers/` | Solo orquestación: validar entrada, llamar servicios, devolver vista/JSON. Sin lógica de negocio. |
| `Services/` | Lógica de negocio e integraciones (clientes HTTP, acceso a datos). Registrados por DI. |
| `Options/` | Clases de configuración tipada (`IOptions<T>`), una por sección de `appsettings.json`. |
| `Models/` | Entidades de dominio. |
| `Models` (ViewModels/DTOs) | `*ViewModel` para vistas complejas; `*Dto` para contratos de API. |

## Inyección de dependencias

- Registrar servicios en `Program.cs`. Clientes HTTP como **typed clients**:
  `builder.Services.AddHttpClient<MiClient>()`.
- Configuración tipada: `builder.Services.Configure<MisOptions>(config.GetSection(MisOptions.SectionName))`,
  consumida vía `IOptions<MisOptions>` (constante `SectionName` en la clase de opciones).
- Servicios de negocio normalmente `Scoped`.

## Async

- `async/await` de extremo a extremo siempre que haya I/O (HTTP, BD, archivos).
- Métodos asíncronos con sufijo `Async`. No bloquear con `.Result` / `.Wait()`.

## Respuesta JSON estándar (endpoints AJAX)

```json
{ "success": true, "message": "", "data": {} }
```

- `success`: resultado lógico de la operación.
- `message`: texto para mostrar al usuario (vacío si no aplica).
- `data`: payload tipado (objeto, lista o null).

Mantener este contrato en todos los `JsonResult` que consuma el frontend.

## Manejo de errores

- Validar entrada al inicio del action; devolver mensaje claro, no excepción cruda.
- Capturar excepciones de integración (Epicor/BD) en el servicio, registrarlas y traducirlas
  a `{ success:false, message }` legible.
- No filtrar detalles internos (stack traces, SQL) al cliente.

## Logging

- Usar `ILogger<T>` por DI. **Nunca `Console.WriteLine`** en código de producción.
- Niveles: `Information` (flujo normal), `Warning` (situación recuperable), `Error` (fallo con excepción).
- No registrar secretos ni datos sensibles (credenciales, tokens, datos personales).

## Datos (cuando aplique BD)

- Preferencia: **1) LINQ / EF Core, 2) Stored Procedures, 3) SQL dinámico** solo si es indispensable.
- Parámetros siempre tipados; **nunca** concatenar SQL.
- Paginar consultas grandes. Campos de auditoría (`Activo`, `FechaCreacion`, `FechaModificacion`)
  y Soft Delete cuando aporten valor.

## Sesión y seguridad

- Sesión vía `HttpContext.Session` (ver patrón en MesWeb: idle 30 min, cookie `HttpOnly`).
- Secretos fuera del código y de `appsettings.json` versionado (user-secrets / variables de entorno).
- Validación de sesión / roles mediante filtros cuando el proyecto lo requiera.
