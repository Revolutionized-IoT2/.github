# EV charging cost report

Applies to: the DEFA Power, Electricity Price and Messaging devices of RIoT2.Net.Devices (with a node on RIoT2.Core
2.5.0), the `defa-power-prices.json` and `monthly-charging-report.json` workflow templates of RIoT2.Elsa and the UI's *Charging sessions* card. It
gives an employer the cost of an electric car's charging at home, per quarter-hour, with a market-priced
(exchange-price) electricity contract.

Every charging session on a DEFA Power charger is kept with the energy of each quarter-hour and that quarter-hour's
prices: the spot price, the retailer's margin, the transfer (distribution) price and the electricity tax. You mark
the sessions that are the company's (`business`); once a month the device writes them to a CSV and a PDF, and a
workflow mails both.

## How the cost is worked out

- **Energy.** The device reads the charger's lifetime meter every 15 seconds while it charges, every minute
  otherwise, and a few seconds after each quarter-hour. The increase between two readings is shared between the
  quarter-hours they span, in proportion to time. A session starts when a car is plugged in and ends when it is
  unplugged; its energy is the meter's increase. The PDF also shows the charger's own figure for the session.
- **Price of a quarter-hour**, in c/kWh with VAT: spot + `marginPrice` + transfer + `electricityTax`. The spot price
  is the Electricity Price device's quarter-hour price (ENTSO-E day-ahead, with its `vat`). The transfer price is
  `transferPrice`, or with `transferTariff` `dayNight` the `transferNightPrice` from `transferNightStart` to
  `transferNightEnd`, by the quarter-hour's local start time.
- **Cost of a quarter-hour** = its kWh × its price / 100, in euros. A session's cost is the sum of its quarter-hours,
  and the report also gives it by component.
- **Frozen prices.** A quarter-hour gets its prices when its spot price is known, with the tariff as it is then.
  Changing the tariff later doesn't change past sessions, unless you `recalculate` a month.
- **Estimated.** When the charger wasn't read for over 2 minutes (the node or CloudCharge was down), the energy of the
  gap is shared evenly over it, and those quarter-hours are marked estimated (`*` in the PDF, `yes` in the CSV).
- **Incomplete.** A quarter-hour with energy but without a spot price has no cost (`!` in the PDF). Prices that come
  later fill it in for the sessions of the last three days.
- **Months.** A session belongs to the month it ended in, in local time; its quarter-hours are listed even when they
  are in the month before. Monthly fixed fees (the basic charges) aren't in the report.

## 1. Feed the prices to DEFA Power

1. Add an **Electricity Price** device ([devices.md](https://github.com/Revolutionized-IoT2/RIoT2.Net.Devices/blob/main/docs/devices.md)):
   your ENTSO-E `securityToken`, your bidding zone in `domain`, and `vat` (25.5 in Finland).
   - Set `negativePriceVat` to `false` when your contract adds no VAT to negative spot prices (many Finnish
     exchange-price contracts don't); the default adds it.
   - Set the `prices` report's `precision` parameter to `4`: the default 2 rounds the price before it is costed.
2. Import the template `defa-power-prices.json` ([automation.md](automation.md#templates)) on the **Workflows** page. In
   **Prices** choose the Electricity Price device's `prices` report and in **SendPrices** DEFA Power's `prices`
   command, then publish. It sends the series whenever it changes; the SendPrices script is

   ```javascript
   const data = getOutputFrom('Prices', 'EventData'); const text = typeof data === 'string' ? data : String(data);
   return (text.startsWith('{') ? JSON.parse(text) : data).value;
   ```

   If you build the workflow yourself, name the **RIoT Trigger** `Prices`. DEFA Power keeps three days of prices.

## 2. Set the tariff

In DEFA Power's device parameters (prices in c/kWh **with VAT**, as on your bills):

| Parameter | Value |
|---|---|
| `marginPrice` | The retailer's margin on the spot price (the electricity contract). Default 0. |
| `transferTariff` | `flat`, or `dayNight` for a separate night price (the distribution contract). |
| `transferPrice` | The transfer price; with `dayNight` the day price. |
| `transferNightPrice` | The night price, with `dayNight`. |
| `transferNightStart`, `transferNightEnd` | The night hours in local time, default `22:00` and `07:00`. |
| `transferNightStandardTime` | `true` when the distribution company counts the night in standard (winter) time all year: then in summer it is 23:00-08:00 on the clock. |
| `electricityTax` | The electricity tax and the security of supply fee together, with VAT. The distribution bill shows them. |
| `reportHolder` | Printed on the report, for example your name and the car's registration. |
| `reportNumberFormat` | `comma` (default): decimal commas and `;` between CSV fields, as Excel in Finland reads them; `point`: decimal points and `,`. |

A value that isn't valid (a negative price, a time that isn't `HH:mm`, an unknown tariff) stops the device with a
message naming the parameter. Save the node configuration; the device restarts with the tariff.

## 3. Mark the business sessions

A new session is `private`, or `business` with `defaultSessionUse` `business` (when the car is charged at home only
for work). Mark a session:

- on the dashboard: add a **Charging sessions** card (step 5) and tap a session's Business/Private chip;
- with the connector's **mark session business or private** command (`business` or `private`): it marks the session
  of the car plugged in, or without one the last session, so a button or a workflow can mark it when the car leaves;
- with the device's **mark charging session** command `{ "id": "<id>", "use": "business" }`, for any session of
  this and the last two months; the ids are in the `sessions` report.

A report already created for the month is written again when one of its sessions is marked.

## 4. Mail the report every month

1. Add a **Messaging** device with your SMTP server ([devices.md](https://github.com/Revolutionized-IoT2/RIoT2.Net.Devices/blob/main/docs/devices.md)).
2. Import `monthly-charging-report.json` ([automation.md](automation.md#templates)) on the **Workflows** page:
   - `CreateReport`: choose DEFA Power's **create charging cost report** command.
   - `MonthlyReport`: choose DEFA Power's **monthly charging report** report.
   - `MailReport`: choose the Messaging device's **send mail message** command, and change
     `accounting@example.com` in its value to the address the report goes to.
3. Publish it. On the 3rd of every month at 08:00 the device writes the last month's report, and the mail with the
   CSV and the PDF follows. The 3rd leaves time to mark the last sessions of the month.

To send a corrected report, mark the sessions and send the **create charging cost report** command with `previous`
(or `yyyy-MM`): a report of last month is mailed again. A report of another month is only written.

The files are `charging-<yyyy-MM>-<id>.csv` and `.pdf` in the node's documents folder `Data/documents`
([ADR 0023](../adr/0023-node-documents.md)):

- **CSV**: one row per charged quarter-hour of each business session: session id, charger, session start and end,
  quarter-hour start, kWh, spot, margin, transfer, tax, price (c/kWh), cost (€) and estimated.
- **PDF**: the month, who it is for, the tariff, a table of the sessions with their kWh and cost by component and the
  totals, notes on estimated or incomplete sessions, and each session's quarter-hours.

## 5. The dashboard card

In the dashboard editor, add a **Charging sessions** card. Bind its *Sessions* element to DEFA Power's **charging
sessions** report and **mark charging session** command, and its *Create report* element to the **create charging
cost report** command. The card lists the newest sessions of this and last month (three, unless its *Sessions on the
card* setting says otherwise) with their kWh and cost, marks one still charging, an incomplete one and an estimated
one, totals the business sessions, and links the month's CSV and PDF through the orchestrator
(`GET /api/nodes/{id}/documents/{name}`). **All sessions** opens the whole list.

## A wrong tariff

Fix the parameter and save; new quarter-hours get the new tariff. To price a month again, send the **recalculate
charging costs** command with `current`, `previous` or `yyyy-MM`: every quarter-hour of the month gets the margin,
transfer and tax as they are now; the spot prices stay. A report already created for the month is written again.
Mail it again as in step 4.

## Where the data is

- The sessions: `Data/defapower-<hash>-sessions-<yyyy-MM>.json` on the node, one file per month, kept until you
  delete them. The open session is in `Data/defapower-<hash>.json`.
- The reports: `Data/documents/` on the node.

Both are on the node's data volume, which the system backup (`deploy/backup.sh`,
[backup-and-restore.md](backup-and-restore.md)) includes. Anyone on the network can download the reports while the
security mode is off ([ADR 0002](../adr/0002-isolated-network-security-model.md)).
