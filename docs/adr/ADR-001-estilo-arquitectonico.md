# ADR-001: Usar arquitectura hexagonal

## Estado

Aceptado (2026-12-03). Propuesto el 2026-11-29; el docente lo revisó en la iteración 1 y lo aprobó sin cambios.

## Contexto

La pasarela de pago y la mensajería se deben poder cambiar sin modificar el núcleo (OB-03, RT-04, EAC-01, EAC-02). El núcleo no puede depender de frameworks, base de datos, web ni proveedores (RT-01), y el tiempo es un puerto (RT-03). El equipo tiene 3 personas y dos semanas (RN-01). PA-01 exige decidir la estructura general.

## Alternativas consideradas

| Criterio | A) Hexagonal | B) Clean Architecture |
|----------|--------------|-----------------------|
| Pasarela y mensajería intercambiables (RT-04, EAC-01, EAC-02) | Es su idea central: cada proveedor es un adaptador de un puerto | También lo logra, con gateways en la capa de adaptadores de interfaz |
| Núcleo independiente (RT-01) | Un límite: dentro y fuera del hexágono | Varios límites concéntricos; separa además entidades y casos de uso |
| Reloj como puerto (RT-03) | Directo: puerto de salida | Directo: interfaz definida por el caso de uso |
| Interfaz web simple (RT-05) | El adaptador web traduce y pinta | Presentadores y modelos de vista, útiles en interfaces complejas |
| Cantidad de piezas (RN-01) | Menos capas obligatorias | Más clases por caso de uso |
| Organización interna del núcleo | No la define; hay que acordarla | La define con detalle |

## Decisión

Se propone la opción A. El driver dominante es intercambiar sistemas externos y la interfaz es simple, por lo que las piezas adicionales de B aportan poco en este plazo. Como la hexagonal no organiza el interior, se separan `dominio/`, `aplicacion/` y `puertos/` dentro de `hexagono/`.

Es un solo proceso web. La regla de dependencia es: `hexagono/` no importa `adaptadores/`, `configuracion/` ni bibliotecas de infraestructura.

## Consecuencias

### Positivas

- Cambiar un proveedor no toca el núcleo.
- La regla se comprueba revisando los imports.

### Negativas y costos aceptados

- Más interfaces y traducciones que en una aplicación en capas.
- El orden interno depende de la disciplina del equipo.

### Riesgos asumidos

- R-03: que un puerto use términos de un proveedor. Mitigación: dos pasarelas de comportamiento distinto y revisión en cada pull request.

### Vistas que modifica

[Lógica](../vistas/01-logica.md) y [Desarrollo](../vistas/03-desarrollo.md).
