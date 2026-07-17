# Referencia — Componentes UI (Bootstrap 5 + librerías)

> Material de referencia para la skill `aspnet-enterprise-dev`. Cómo integrar e inicializar
> el stack de UI estándar. Cargar las librerías una sola vez (idealmente en `_Layout.cshtml`)
> y aplicar el tema de marca (`brand-theme.md`).

## Base

- **Bootstrap 5** + **Bootstrap Icons** para layout, grid, cards, modales, offcanvas.
- Vistas responsive, mobile-first, accesibles. Reutilizar las clases de marca (`.panel`, `.btn`, `.field`).
- Para AJAX, jQuery + el contrato JSON estándar `{ success, message, data }` (ver `conventions.md`).

## DataTables — listados

Paginación, orden, búsqueda, responsive y exportación.

```javascript
$('#tabla').DataTable({
    responsive: true,
    language: { url: '//cdn.datatables.net/plug-ins/2.0.0/i18n/es-MX.json' },
    // Para volúmenes grandes: serverSide + ajax al endpoint del Controller.
    columns: [
        { data: 'codigo', title: 'Código' },
        { data: 'nombre', title: 'Nombre' }
    ]
});
```

- Exportación Excel/PDF con botones (`dom: 'Bfrtip'`, extensión Buttons) solo cuando se pida.
- Para catálogos grandes preferir `serverSide: true` y paginar en backend.

## SweetAlert2 — confirmaciones y errores críticos

```javascript
// Confirmar antes de eliminar.
const r = await Swal.fire({
    title: '¿Eliminar registro?',
    text: 'Esta acción no se puede deshacer.',
    icon: 'warning',
    showCancelButton: true,
    confirmButtonText: 'Eliminar',
    cancelButtonText: 'Cancelar',
    confirmButtonColor: '#c8341e',   // --danger
    cancelButtonColor: '#0053A2'     // --azul
});
if (r.isConfirmed) { /* llamar al endpoint */ }
```

Usar para: confirmaciones, eliminaciones, advertencias y errores críticos.

## Toastr — notificaciones no bloqueantes

```javascript
toastr.options = { positionClass: 'toast-bottom-right', timeOut: 3500 };
toastr.success('Guardado correctamente');
toastr.error('No se pudo completar la operación');
```

Usar para: éxito, información, advertencias y errores no críticos (resultado de AJAX).

## Select2 — combos avanzados

```javascript
$('#cliente').select2({
    theme: 'bootstrap-5',
    placeholder: 'Seleccione…',
    ajax: {                          // carga remota para catálogos grandes
        url: '/Clientes/Buscar',
        dataType: 'json',
        delay: 250,
        data: params => ({ q: params.term }),
        processResults: d => ({ results: d.data })   // usa el .data del contrato JSON
    }
});
```

Usar para: catálogos grandes, búsquedas dinámicas y combos dependientes (encadenar con `.on('change')`).

## Chart.js — dashboards

```javascript
new Chart(document.getElementById('grafico'), {
    type: 'bar',                     // bar | line | doughnut | area
    data: {
        labels: model.labels,
        datasets: [{ label: 'Producción', data: model.valores,
                     backgroundColor: '#0053A2' /* --azul */ }]
    },
    options: { responsive: true, maintainAspectRatio: false }
});
```

Preparar los datos en el Controller/API (no calcular en la vista). Usar los colores de marca.

## Patrón AJAX estándar (jQuery)

```javascript
$.ajax({
    url: '/Modulo/Accion',
    method: 'POST',
    data: payload,
    beforeSend: () => mostrarLoading(true),
    success: res => {
        if (res.success) { toastr.success(res.message || 'Listo'); /* usar res.data */ }
        else { toastr.error(res.message || 'Error'); }
    },
    error: () => toastr.error('Error de comunicación con el servidor'),
    complete: () => mostrarLoading(false)
});
```

Siempre: indicador de *loading*, manejo de `error`, y lectura del contrato `{ success, message, data }`.
