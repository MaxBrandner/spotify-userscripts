# Spotify Web: Number keys jump within the song

A userscript for the Spotify web player. Press a number key to jump within the current song, like on YouTube: `4` jumps to 40 %, `0` back to the start.

## Behaviour

| Key | What happens |
|---|---|
| `0` | jump to the start of the song |
| `1` … `9` | jump to 10 % … 90 % of the song |

- **Number pad:** the digits on the number pad work too.
- **Paused songs** stay paused; only the position changes.
- **Text fields:** inside the search field or any other text field, digits are typed as usual.
- **Key combinations:** `Ctrl`, `Alt` or `Cmd` with a digit are left alone, so switching browser tabs still works.
- **Ads** cannot be skipped through: the keys do nothing while Spotify does not allow seeking.

## Limitations

- **Tested** with Firefox, Tampermonkey, a Free account and the English interface. Other browsers and Premium accounts are untested.
- **Depends on Spotify:** the script uses Spotify's internal player object, found through the page's React tree. A Spotify update can break this at any time. The number keys then do nothing.
