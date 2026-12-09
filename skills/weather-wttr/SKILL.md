---
name: weather-wttr
description: "Use when the user asks about the weather, temperature, rain, wind, humidity, a forecast for today or the next days, sunrise/sunset or the moon phase of a place, fetched with curl from wttr.in."
---

# Pre-requisites

- `curl` (preinstalled on macOS and most Linux distributions; `brew install curl`).
- `jq` for JSON output (`brew install jq`).
- No API key or account. Needs internet access to `https://wttr.in`.

# Restrictions

- Read-only: `GET` requests to `https://wttr.in` only.
- Always pass `-s -m 10` (silent, 10-second timeout).
- Ask the user for a location rather than omitting it. With no location,
  wttr.in geolocates the caller's IP address, which may be wrong (VPN, proxy)
  and reveals it to the service.
- Location strings are sent to an external service; do not send anything the
  user marked as private.
- Fetch once per question. The service rate-limits clients: no loops,
  polling or one request per hour of a forecast. Use `format=j1` to get
  everything in one request.

# Basics

URL shape: `https://wttr.in/<location>?<options>`. Quote the URL in the shell,
since `?` and `&` are special.

| Location form | Example |
| --- | --- |
| City, `+` for spaces | `New+York`, `Hong+Kong` |
| City with country | `Paris,France` |
| Landmark search (`~`) | `~Eiffel+Tower` |
| 3-letter airport code | `hkg`, `lax` |
| Latitude,longitude | `35.68,139.69` |
| Location of a domain's server (`@`) | `@github.com` |
| Moon phase | `Moon`, `Moon@2026-12-25` |

Options combine without separators, e.g. `?0Tm` or `?format=3&m`.

| Option | Meaning |
| --- | --- |
| `0` / `1` / `2` | Current weather only / plus today / plus today and tomorrow (default: 3 days) |
| `T` | No ANSI colour codes (always use for agent reading) |
| `n` | Narrow view (day and night only) |
| `q` / `Q` | Quiet: drop the "Weather report" heading / and the location line |
| `m` / `u` / `M` | Metric / US units / wind in m/s |
| `lang=<code>` | Language, e.g. `lang=ja`, `lang=zh-tw` |
| `format=<fmt>` | One-line custom output, or `j1` for JSON |

# Usage

## One-line summary

```bash
curl -s -m 10 'https://wttr.in/Tokyo?format=3'
# Tokyo: ⛅️  +12°C
```

Custom one-line output with `format=`; URL-encode spaces as `+` and `%` stays
literal:

```bash
curl -s -m 10 'https://wttr.in/Tokyo?format=%l:+%C+%t+(feels+%f),+humidity+%h,+wind+%w,+rain+%p&m'
```

| Code | Meaning |
| --- | --- |
| `%l` | Location |
| `%c` / `%C` | Condition icon / condition text |
| `%t` / `%f` | Temperature / feels-like |
| `%h` | Humidity |
| `%w` | Wind |
| `%p` | Precipitation (mm per 3 hours) |
| `%P` | Pressure (hPa) |
| `%u` | UV index |
| `%m` / `%M` | Moon phase icon / moon day |
| `%D` / `%S` / `%z` / `%s` / `%d` | Dawn / sunrise / zenith / sunset / dusk |

## Full report

```bash
curl -s -m 10 'https://wttr.in/Tokyo?0Tq'    # current conditions only
curl -s -m 10 'https://wttr.in/Tokyo?2Tnq'   # today and tomorrow, narrow
```

## JSON (`format=j1`)

Use JSON when the answer needs exact numbers or a calculation. One request
returns current conditions, the resolved location and three days of 3-hourly
forecasts.

```bash
# Resolved location and current conditions
curl -s -m 10 'https://wttr.in/Tokyo?format=j1' | jq '{
  area: (.nearest_area[0] | "\(.areaName[0].value), \(.region[0].value), \(.country[0].value)"),
  now: (.current_condition[0] | {observation_time, temp_C, FeelsLikeC, humidity,
        windspeedKmph, winddir16Point, precipMM, uvIndex, desc: .weatherDesc[0].value})
}'

# Daily max/min, sunrise/sunset and moon phase for the next 3 days
curl -s -m 10 'https://wttr.in/Tokyo?format=j1' | jq '.weather[] | {date, maxtempC, mintempC,
  sunrise: .astronomy[0].sunrise, sunset: .astronomy[0].sunset, moon: .astronomy[0].moon_phase}'

# Today's 3-hourly chance of rain and temperature (time "900" = 09:00 local)
curl -s -m 10 'https://wttr.in/Tokyo?format=j1' | jq -r '.weather[0].hourly[] |
  "\(.time)\t\(.chanceofrain)%\t\(.tempC)°C\t\(.weatherDesc[0].value)"'
```

Other hourly fields: `chanceofsnow`, `chanceofthunder`, `chanceofsunshine`,
`WindGustKmph`, `precipMM`, `humidity`, `uvIndex`. Fahrenheit and miles
variants exist for each metric field (`temp_F`, `windspeedMiles`, ...).

## Moon phase

```bash
curl -s -m 10 'https://wttr.in/Moon?T'
curl -s -m 10 'https://wttr.in/Moon@2026-12-25?T'
```

# Output

- For a quick answer, use `format=3` or a custom `format=`; for a forecast
  or a question needing numbers, use `format=j1` with `jq`.
- State the location wttr.in resolved (`.nearest_area[0]` or `%l`): it may
  pick a nearby place with the same name or a different station (e.g. a city
  name resolving to an island in the same prefecture). If it looks wrong,
  retry once with a more specific form (country, coordinates or `~landmark`).
- Times in `hourly` and `astronomy` are local to the location.
- If the response is empty, says `Unknown location`, or is an HTTP error or
  a "service unavailable"/rate-limit message, report that to the user instead
  of retrying repeatedly.
