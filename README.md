# ETRA Raccolta differenziata for Home Assistant

Unofficial Home Assistant integration for the door-to-door waste collection
calendar of [ETRA S.p.A.](https://www.etraspa.it) (Brenta / Padova area, Italy).
It reads the same per-street calendar shown on the ETRA website and tells you
what is collected **today** and **tomorrow**.

> Not affiliated with or endorsed by ETRA S.p.A. Data comes from the public
> calendar page of www.etraspa.it; if the site changes, the integration may break.

_Integrazione non ufficiale per il calendario della raccolta porta a porta di ETRA:
mostra cosa ritirano oggi e domani all'indirizzo scelto. Italiano più sotto._

## Installation

### Marketplace / HACS (custom repository)

1. Open the Marketplace (HACS) → ⋮ → **Custom repositories**.
2. Add `https://github.com/privatepenguinzero/ha-etra-rifiuti`, category **Integration**.
3. Install **ETRA Raccolta differenziata** and restart Home Assistant.

### Manual

Copy `custom_components/etra_rifiuti` into your `config/custom_components/` folder
and restart Home Assistant.

## Setup

**Settings → Devices & services → Add integration → ETRA Raccolta differenziata**

1. Pick your municipality.
2. Pick the street, type the house number (some streets are split into zones by
   number) and the customer type (household or business).

You can add more addresses by repeating the setup.

ETRA publishes a per-street calendar for about 55 of the 73 municipalities it
serves. For the others (for example Asiago, Marostica, Noventa Padovana) the
website only offers a PDF, and setup will say so.

## Entities

| Entity | State | Attributes |
| --- | --- | --- |
| `sensor.…_collection_today` | `Umido`, `Umido e Secco`, `Niente`, or `Non ancora pubblicato` | `data`, `rifiuti` (list), `icone`, `pubblicato`, `zona` |
| `sensor.…_collection_tomorrow` | same, for tomorrow | same |
| `sensor.…_next_collection` | date of the next collection | `rifiuti`, `descrizione`, `tra_giorni` |
| `sensor.…_zone` | collection zone ETRA assigns to the address (e.g. `B`) | |
| `calendar.…_calendar` | one all-day event per collection day | |

The icon follows the first waste type (umido, secco, plastica, carta, vetro, verde).
The website shows the previous, current and next month; the next month usually
appears near the end of the current one. Until then tomorrow's sensor reads
`Non ancora pubblicato` on the last day of the month. The calendar is fetched every
6 hours and stored locally, so a website outage does not blank the sensors.

## Dashboard card

The integration ships its own card, loaded automatically (no extra resource to add).
In a dashboard: **Add card → ETRA Raccolta differenziata**, or in YAML:

```yaml
type: custom:etra-rifiuti-card
entity: sensor.etra_via_roma_1_rubano_next_collection   # the "Next collection" sensor
giorni: 3            # days to show, 2 to 7
titolo: Raccolta differenziata   # optional, "" hides the header
nascondi_vuoti: false            # true hides days without collection
```

Each material gets its own coloured icon (umido, secco, plastica, carta, vetro,
verde, pannolini, indumenti, ingombranti); tomorrow is highlighted with a
"put it out tonight" hint.

![card](docs/card.png)

### Example: a reminder the evening before

```yaml
automation:
  - alias: Bins reminder
    triggers:
      - trigger: time
        at: "20:00:00"
    conditions:
      - condition: template
        value_template: "{{ state_attr('sensor.etra_via_roma_1_rubano_collection_tomorrow', 'rifiuti') | length > 0 }}"
    actions:
      - action: notify.notify
        data:
          message: "Tonight put out: {{ states('sensor.etra_via_roma_1_rubano_collection_tomorrow') }}"
```

## Italiano

Integrazione non ufficiale. Si installa dal Marketplace (HACS) aggiungendo questo
repository come *repository personalizzato* di tipo *Integrazione*, poi
**Impostazioni → Dispositivi e servizi → Aggiungi integrazione → ETRA Raccolta
differenziata**: si sceglie il comune, la via e il numero civico.

Crea i sensori *Raccolta oggi*, *Raccolta domani*, *Prossima raccolta*, *Zona*
(la zona di raccolta, es. B, come la indica ETRA per quel civico) e un calendario. Per la plancia c'è la scheda `custom:etra-rifiuti-card`
(da 2 a 7 giorni, un'icona per materiale). Lo stato è il testo da mostrare (es. `Umido e Secco`, `Niente`); in
`rifiuti` c'è l'elenco. Il rifiuto va esposto la sera prima.

## License

MIT
