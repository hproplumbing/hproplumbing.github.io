# H Pro Plumbing website

A plain, one-page website. No build tools, nothing to install. You can open `index.html` by double-clicking it.
Everything below can be done on github.com in your browser. After any change, wait about a minute and refresh the website.

## Add a new photo

1. Open this repository on github.com and click the **`images`** folder.
2. Click **Add file → Upload files**, drag your photos in, then click **Commit changes**.

That's it. Within a minute or two the photos appear under "More from the job site". A small automatic helper (see the **Actions** tab) does three things for you:

1. **Removes hidden location data.** Photos straight from a phone camera can contain the exact GPS location of the job, which would reveal a customer's address.
2. **Turns photos upright** if the phone saved them sideways.
3. **Shrinks very large photos** so the website stays fast on a phone.

### Important: protect customers' addresses

The helper cleans the photo *on the website*, but the original file you uploaded stays in the repository's history, and anyone who digs through that history could still find its location data. So the best protection is to **never upload a photo that still has location data**:

- **Easiest:** send photos to yourself on **WhatsApp** and save them from there. WhatsApp removes location data. All the current photos came this way.
- **From an iPhone:** in Photos, tap the photo → **Share** → **Options** (top of the share sheet) → switch **Location** off → save or send.
- **Keep the repository Private if you can** (GitHub Pages on a private repository needs a paid GitHub plan). A public repository is visible to everyone.

Also, only post photos of customers' homes if the customer is comfortable with it.

### Describe your photos (optional, helps Google and screen readers)

Open `images/descriptions.txt` and add one line per photo: the exact file name, a `|`, and a short description, for example:

`PHOTO-2026-12-20-10-15-00.jpg | Basement floor drain cleared and tested`

Photos without a line still work. If you give a photo a words-only file name such as `kitchen-sink-install.jpg`, the site turns that into its description automatically.

- Use `.jpg`, `.jpeg`, `.png` or `.webp`. (iPhone `.heic` photos won't display. Send them through WhatsApp, or choose **Most Compatible** in the iPhone camera settings.)
- Newest file name shows first. WhatsApp and phone photos have the date in their name, so the newest job comes first.
- To remove a photo: open it in the `images` folder, click the trash can, then **Commit changes**.

## Change your phone number, area, email or licence

These are written directly in **`index.html`**. Open it on github.com, click the pencil icon, and press `Ctrl+F` (or `Cmd+F`) to search.

- **Phone:** search for `647-961-6766` and replace it everywhere. Search for `6479616766` as well (that's the tap-to-call part).
- **Email or licence line:** in the "Let's fix yours" section there are two commented-out lines. Remove the `<!--` and `-->` around the one you want and type your details.

## Add or change a customer review

In `index.html`, search for `quotes`. Copy one whole `<figure> ... </figure>` block, paste it below the last one, and change the words.

## Turn on the contact form (one time, about 5 minutes)

The form needs a free service to deliver the messages to your email.

1. Go to **formspree.io** and sign up with the email where you want messages to arrive.
2. Create a new form. Formspree gives you a link that looks like `https://formspree.io/f/abcdwxyz`.
3. In `index.html`, search for `<form id="contact-form"`. Paste your link between the quotes of `action=""` and commit.

Until you do this, pressing "Get my free quote" opens a ready-to-send text message to your phone number with what the visitor typed (works on phones; on a computer it may do nothing, and the page tells them to call).

## Publish on GitHub Pages (one time)

On github.com: **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `(root)` → Save.**
Your site address will appear on that page.

## What's what

| Path | What it is |
| --- | --- |
| `images/` | **Your photo drop folder.** Everything in it appears in the gallery. |
| `index.html` | The page and all its words |
| `style.css` | How the page looks (you shouldn't need to touch this) |
| `assets/` | The few photos used in the story at the top of the page |
| `thumbs/` | Small gallery previews, made automatically from `images/`. Leave it alone. |
| `scripts/` and `.github/` | The helper that cleans new photos and updates the gallery. Leave these alone. |
