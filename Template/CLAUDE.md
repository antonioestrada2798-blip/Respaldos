# Template — Base para soluciones ASP.NET Core 8 (Películas Útiles)

Plantilla de arranque para nuevas soluciones empresariales en ASP.NET Core 8 MVC.
Hoy es el scaffold por defecto de .NET; al iniciar una solución real se construye
sobre esta base siguiendo los estándares de abajo.

> **Estándares generales** (idioma, principios Clean Code/SOLID, "preguntar antes de
> asumir", seguridad, formato de entrega) viven en el `CLAUDE.md` global del usuario y
> aplican aquí. Este archivo solo cubre lo **específico de este proyecto** y **sobrescribe
> el stack por defecto** (que en el global es Python) por el stack .NET de abajo.

---

## Stack (sobrescribe el default global)

- **Backend:** C# / ASP.NET Core 8 MVC (`Microsoft.NET.Sdk.Web`), Nullable + ImplicitUsings habilitados.
- **Frontend:** Bootstrap 5, JavaScript ES6, jQuery, AJAX. Al crecer: DataTables, SweetAlert2, Toastr, Select2, Chart.js.
- **Datos:** SQL Server (EF Core / Stored Procedures) cuando se requiera — aún no hay BD configurada en la plantilla.
- **ERP (opcional):** Epicor Kinetic REST v2 — patrón de integración en `.claude/skills/aspnet-enterprise-dev/references/epicor-config.md`.

Versiones por defecto si no se indica: **.NET 8**, Bootstrap 5.

---

## Comandos

Desde la raíz de la solución (donde está `Template.sln`):

```bash
dotnet build                 # compila la solución
dotnet run --project App     # ejecuta la app web
```

> Aún **no hay proyecto de tests**. Al agregar cobertura, crear un proyecto de pruebas
> separado, añadirlo a `Template.sln` y documentar el comando aquí.

---

## Estructura actual (scaffold por defecto)

```
Template/
├── Template.sln
└── App/
    ├── Controllers/    HomeController
    ├── Models/
    ├── Views/          Home (Index, Privacy), Shared (_Layout, Error)
    ├── wwwroot/        css/site.css (default, sin marca), js, lib (bootstrap, jquery)
    ├── Program.cs      AddControllersWithViews, ruta default Home/Index
    ├── appsettings.json
    └── appsettings.Development.json
```

Al construir una solución real, organizar según la arquitectura elegida
(MVC clásico o N-capas) — ver la skill `aspnet-enterprise-dev`.

---

## Configuración y secretos

- `appsettings.json` solo contiene config no sensible. **Nunca** commitear cadenas de
  conexión, API keys ni contraseñas.
- Para secretos en desarrollo, usar user-secrets:
  ```bash
  dotnet user-secrets init --project App
  dotnet user-secrets set "ConnectionStrings:Default" "..." --project App
  ```
- En producción, usar variables de entorno o el gestor de secretos del host.

---

## Identidad de marca (pendiente de aplicar)

El `site.css` actual es el de la plantilla por defecto. Al iniciar una solución real,
aplicar el tema corporativo (Manual de Marca MCMR12.1):

- **Azul institucional** `#0053A2` (PANTONE 2728 C) — principal.
- **Verde institucional** `#4B863B` (PANTONE 363 EC) — secundario / estados positivos.
- **Tipografía web:** Montserrat. **Eslogan:** "Keep Working Together".

Centralizar las variables en `wwwroot/css/site.css` (`:root`) como `--azul`, `--verde`,
etc., y usarlas en lugar de colores hardcodeados. Mantener tema claro corporativo.

---

## Generar features

El "cómo construir" (CRUD, EF Core, vistas, AJAX, Epicor) está en la skill
`.claude/skills/aspnet-enterprise-dev/SKILL.md`. Invocarla al crear o ampliar funcionalidad.
