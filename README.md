# UnDuo — Columbia Duo codes in your password manager

Lets you sign in with Columbia's Duo using a 6-digit passcode filled in by your password manager, instead of approving a push in the Duo Mobile app.

## How it works

Duo Mobile's passcodes are ordinary time-based one-time codes (TOTP: SHA1, 6 digits, 30 seconds). `unduo.py` registers itself with Duo as a new "tablet" running Duo Mobile, receives that device's secret key, and prints it in a form any authenticator or password manager accepts.

It's a Python port of the terminal method published at <https://unduo.me/> ([source](https://github.com/UnDuoMe/unduo.me)).

- Nothing is saved to disk. The activation link is read as hidden input.
- It only handles **passcodes**, not Duo Push.
- It needs `python3` and `openssl`, both preinstalled on macOS. No other packages.

Download it once:

```
git clone https://github.com/RubberDucke825/unduo.git
```

## 1. Get an activation link

1. Open a **private window** (Cmd+Shift+N). A normal window may sign you straight in and skip Duo.
2. Go to <https://courseworks2.columbia.edu> and sign in with your UNI and password.
3. At the Duo screen, click **Other options → Manage devices**, and confirm with your phone when asked.
4. Click **Add a device → Tablet → Duo Mobile**, and skip ahead until a QR code appears.
5. Get the activation in one of two ways:
   - right-click the QR code → **Copy Image Address**, or
   - click **Email me an activation link** and copy the link from the email. Links rewritten by `urldefense.com` work fine.

The right link contains `/activate/` (or the QR's `frame/qr?value=`). A link with `/prompt/` is the Duo login screen, not an activation, and won't work.

**Each activation works only once and expires**, usually within a day. Don't open it in your browser first.

## 2. Run the script

Run this in your own Terminal window:

```
cd unduo
python3 unduo.py
```

Paste the link at `Activation:`. Your typing is hidden. The script prints:

```
Organization: Columbia University
Secret key:   ABCD...                       ← the "setup key"
otpauth URI:  otpauth://totp/Duo:...
Current code: 123456
```

Copy the **Secret key** before closing the window. If you lose it, it can't be recovered, so start again from step 1.

## 3. Save it in Apple Passwords

Chrome's built-in password manager can't store one-time-code keys, so use Apple Passwords plus its Chrome extension.

1. Open the **Passwords** app. Find your Columbia login, or create one with your UNI and password.
2. Click **Edit → Set Up Verification Code… → Enter Setup Key**, and paste the **Secret key**.
3. Under **Websites**, add Columbia's Duo server. Use only the domain, never a full `/prompt/...?authkey=...` address:
   ```
   https://api-e7d4574d.duosecurity.com
   ```
4. Check that the code shown in Passwords matches the script's **Current code**.
5. Install the **iCloud Passwords** extension from the Chrome Web Store and turn it on when Passwords asks.

Other password managers work too. Paste the `otpauth://` link, or the key, into their one-time-password field:
- **1Password:** "One-Time Password" field.
- **Bitwarden:** "Authenticator key (TOTP)". Showing the codes needs Premium.

## 4. Test it

1. Open a private window and sign in to CourseWorks.
2. At Duo, click **Other options → Duo Mobile passcode**.
3. Let the iCloud Passwords extension fill in the code, or paste it.

Duo usually remembers the method you used last, so after a few logins it should open straight to the passcode box.

## 5. Clean up

- In Terminal, press **Cmd+K** to clear the printed key, then close the window.
- In Duo **Manage devices**, rename the new tablet to something like "Password manager".
- Keep Duo Mobile on your phone as a backup.

## Removing it

In Duo **Manage devices**, delete the tablet you added. Duo stops accepting its codes right away, even if someone has a copy of the key. Then remove the verification code from Apple Passwords. Your phone's Duo Mobile is unaffected.

## Troubleshooting

| Problem | Fix |
|---|---|
| Columbia signs you straight in, with no Duo screen | Use a private window, or sign out at <https://cas.columbia.edu/cas/logout> |
| No "Manage devices" option | Self-service may be off. Ask the CUIT service desk |
| `Duo said: ...invalid/expired...` | The link was already used or expired. Add another tablet and get a new link |
| `Couldn't find a Duo activation` | You pasted a `/prompt/` link or something else. You need the `/activate/` link or the QR image address |
| `uses counter-based (HOTP) passcodes` | Duo isn't using time-based codes for this account, so this method can't work. Delete the new tablet in Manage devices |
| Code is rejected | Check your Mac's clock is set automatically (System Settings → General → Date & Time) |

## Security notes

- Treat the secret key like a password. Anyone who has it can generate your Duo codes.
- Keeping the passcode in the same place as your password removes the "something you have" part of two-factor. Your password manager's lock is now what protects you.
- Unofficial Duo clients may go against Columbia's IT policies. Using this is your call.
- Never share `/activate/` links or `/prompt/...?authkey=` links.

## Tests

The tests run offline and never contact Duo:

```
python3 -m unittest -v
```
