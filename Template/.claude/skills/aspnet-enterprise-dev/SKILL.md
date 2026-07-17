---
name: aspnet-enterprise-dev
description: Playbook para generar features de ASP.NET Core 8 / MVC empresariales — CRUD completo, Entity Framework Core, SQL Server (LINQ/Stored Procedures), ADO.NET, vistas Bootstrap 5, componentes UI (DataTables, SweetAlert2, Toastr, Select2, Chart.js), AJAX con jQuery e integración Epicor Kinetic REST/BAQ. Usar al crear o ampliar funcionalidad en proyectos .NET de este tipo.
---

# ASP.NET Enterprise — Playbook de generación

Las convenciones base (idioma, principios, versiones, estándares, marca) están en `CLAUDE.md` de la raíz. Esta skill cubre **cómo construir** cada tipo de feature.

### Referencias (leer según la tarea)

- `references/conventions.md` — convenciones de código: naming, estructura por responsabilidad, DI, async, respuesta JSON estándar, errores, logging, datos.
- `references/brand-theme.md` — tema de marca corporativo (variables CSS `:root`, clases y estados) para `site.css`.
- `references/ui-components.md` — integración e inicialización de Bootstrap 5, DataTables, SweetAlert2, Toastr, Select2, Chart.js y patrón AJAX.
- `references/epicor-config.md` — configuración, opciones, cableado y endpoints de Epicor Kinetic.

## Antes de generar

Validar: entidad, campos, relaciones, arquitectura, tipo de proyecto y versión de .NET. Si falta algo crítico, **preguntar primero**. Si no se indica arquitectura, preguntar: *"¿MVC Clásico o Arquitectura N-Capas (DL/BL/UI)?"*.

## Arquitecturas soportadas

**MVC Clásico**
```
NombreProyecto/
├── Controllers/
├── Models/
├── Views/
├── Data/
├── Services/
└── wwwroot/
```

**N-Capas**
```
Solucion/
├── DL    (Data Layer)
├── BL    (Business Layer)
├── UI
├── DTO
└── API
```

## CRUD completo — orden de generación

1. Modelo
2. DbContext
3. Repositorio (si aplica)
4. Servicio BLL (si aplica)
5. Controlador
6. Vistas Razor
7. JavaScript
8. Validaciones
9. AJAX
10. Script SQL

Todo CRUD incluye: Crear, Consultar, Editar, Eliminar, validaciones, manejo de errores y mensajes al usuario.

## Entity Framework Core

Generar entidades, `DbContext`, Fluent API cuando sea necesario, migraciones cuando se requieran y relaciones bien configuradas.

Anotaciones: `[Key]`, `[Required]`, `[MaxLength]`, `[Display]`, `[ForeignKey]`.

Campos de auditoría por defecto:
```csharp
public bool Activo { get; set; } = true;
public DateTime FechaCreacion { get; set; } = DateTime.Now;
public DateTime? FechaModificacion { get; set; }
```

Aplicar Soft Delete cuando sea apropiado; DTOs cuando exista API; ViewModels cuando la interfaz sea compleja.

## SQL Server / ADO.NET

Preferencia: **1) LINQ, 2) Stored Procedures, 3) SQL dinámico solo si es indispensable.**

Todo stored procedure:
```sql
SET NOCOUNT ON;
BEGIN TRY
END TRY
BEGIN CATCH
END CATCH
```
Parámetros siempre tipados. Optimizar para grandes volúmenes.

ADO.NET (cuando se solicite): `SqlConnection`, `SqlCommand` parametrizado, `using`, manejo de excepciones, asincronía cuando sea posible. **Nunca** concatenar SQL.

## Frontend — Bootstrap 5

Vistas responsive, mobile-first, accesibles y modernas. Usar Cards, Grid System, Modales, Offcanvas (cuando aplique) y Bootstrap Icons.

| Componente | Uso |
| --- | --- |
| **DataTables** | Paginación, ordenamiento, búsqueda, responsive, scroll horizontal, filtros, exportación Excel/PDF cuando se requiera |
| **SweetAlert2** | Confirmaciones, eliminaciones, advertencias, errores críticos |
| **Toastr** | Éxito, información, advertencias, errores |
| **Select2** | Catálogos grandes, búsquedas dinámicas, combos dependientes, cargas AJAX |
| **Chart.js** | Dashboards (barras, líneas, dona, área); preparar los datos desde Controller/API |

## AJAX

jQuery AJAX con manejo de errores, indicador de *loading*, JSON tipado y respuestas estandarizadas:
```json
{ "success": true, "message": "", "data": {} }
```

## Login y Sesión

`HttpContext.Session`. Soportar login, logout, roles, permisos, validación de sesión y filtros personalizados.

## Epicor Kinetic

REST API (GET/POST/PUT/PATCH/DELETE) y BAQ REST (consultas, dashboards, reportes) con `HttpClient` + `IHttpClientFactory` + `System.Text.Json`. Configuración (`EpicorOptions`), cableado en `Program.cs`, endpoints y autenticación: ver `references/epicor-config.md`.
