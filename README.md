# Elena · Mi calendario

Webapp adaptable a móvil para anotar horas por día, revisar totales diarios/semanales/mensuales y vestir a Michi, una gatita kawaii original. Al abrir aparece una portada ilustrada para dar la bienvenida.

## Abrir la web

Sirve la carpeta desde un servidor local (por ejemplo, la extensión **Live Server** de VS Code) y abre `index.html`. Los módulos de Firebase no funcionan al abrir el archivo directamente con `file://`.

Para probar la interfaz sin conectarse a Firebase, añade `?demo` a la URL. Este modo guarda los cambios únicamente en el almacenamiento local de ese navegador. Para usar la base de datos, abre la página sin ese parámetro.

## Preparar Firebase

La página usa correo y contraseña con Firebase Authentication y Firebase Realtime Database. En Firebase Console:

1. En **Authentication → Sign-in method**, habilita **Anonymous**.
2. En **Authentication → Sign-in method**, habilita **Correo electrónico/contraseña**.
3. En **Realtime Database → Rules**, aplica estas reglas para que cada persona solo pueda leer y modificar su propio nodo:

```json
{
  "rules": {
    "users": {
      "$uid": {
        ".read": "auth != null && auth.uid === $uid",
        ".write": "auth != null && auth.uid === $uid",
        "coins": {
          "bonus": {
            ".validate": "(!data.exists() && newData.val() === 0) || newData.val() === data.val()"
          }
        }
      }
    }
  }
}
```

La app guarda cada perfil bajo `users/{uid}`. Esta es la única estructura de datos usada por la aplicación:

```text
users/
  <uid>/
    workEntries/
      2026-12-14: 240
    coins/
      earned: 3
      available: 2
      spent: 1
    unlockedOutfits/
    equippedItems/       // shirt, head, neck, hands y prop
```

`workEntries` guarda los minutos trabajados por fecha. Desde aquí se calculan automáticamente los totales diarios, semanales y mensuales. Cada usuario tiene su propio bloque `coins`, con `earned` para las monedas ganadas, `available` para las disponibles y `spent` para las gastadas. Los campos antiguos `highestMilestone`, `coinsSpent` y `entries` se migran y eliminan automáticamente la próxima vez que ese usuario inicia sesión.

## Cómo funcionan las horas y las monedas

- Los modos **Rápido**, **Horario** y **Manual** registran o corrigen minutos del día seleccionado.
- El horario descuenta el descanso. Si la hora final es anterior o igual a la inicial, se interpreta como un turno que termina al día siguiente y se atribuye al día seleccionado.
- Los totales de semana empiezan en lunes.
- Una moneda se gana por cada nuevo hito de 7 horas acumuladas. Los hitos ya alcanzados no se retiran al corregir horas; cada tirada cuesta una moneda y desbloquea una prenda o accesorio distinto.
- La app usa una portada y una mascota SVG originales; la imagen de referencia externa no se copia dentro del proyecto. El ropero incluye ropa, accesorios para la cabeza y el cuello, patitas y objetos 3D como patinetas, tablas de surf, motos, scooters y pelotas. Los objetos equipados se muestran junto a Michi y se pueden combinar mediante los filtros del ropero.

En Safari de iOS se puede usar **Compartir → Añadir a pantalla de inicio**. El widget de escritorio queda para una fase posterior.
