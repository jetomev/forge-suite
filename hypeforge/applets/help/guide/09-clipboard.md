# Clipboard history (applet 9)

**What it does:** remembers the last 200 things you copied — text and pictures, screenshots
included — even after a restart. The **clipboard icon** on the bar counts the new ones.

## How to use it

- **Win + C**, or **click the clipboard icon**: your history, newest first, in a pop-up under the
  bar, in your theme's look. Each copy is a small card: a badge says what it is (text, a link, a
  file or folder, code, a colour — shown as the colour itself), a picture shows its own little
  picture, and the new ones have a **● new** mark. While there are new copies the bar's
  clipboard icon is lit, in the bell's yellow, with their number; opening it puts it back to the icon colour.
- **Type** to find a copy: the list narrows as you type. **↓** goes into the list.
- **Enter**, or **a click**, puts that copy back on the clipboard — text or picture — and closes
  the pop-up; then **Ctrl + V** where you want it.
- **✕** (or **Delete**) forgets one copy. **✎** on a picture opens it in swappy to draw on it.
- **Clear all** at the top empties the whole history; it asks first (**Yes** / **No**). A **right
  click on the icon** opens the pop-up already asking.
- **Esc**, a click outside, or Win + C again closes it.
- **Passwords:** password managers mark what they copy as secret, and the history skips
  those.

## Settings

How many copies are kept: `~/.config/cliphist/config` (`max-items`).
