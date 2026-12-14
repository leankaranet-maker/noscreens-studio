# noscreens studio

Το στούντιο που φτιάχνει τα Shorts για τα δύο brands του noscreens: το faceless (γραφικά + AI φωνή) και το brand με
το AI avatar. Δουλεύει μέσα από το Claude Code στον υπολογιστή σου: εσύ λες τι θέλεις, το Claude γράφει, μοντάρει και
ετοιμάζει τα αρχεία και τα κείμενα για το Metricool.

## Πώς ξεκινάς (μία φορά)

1. Ο Λέανδρος σε προσθέτει στο ιδιωτικό repo στο GitHub. Αποδέξου την πρόσκληση από το email σου.
2. Στο Claude desktop app, καρτέλα **Code**, άνοιξε έναν άδειο φάκελο `C:\noscreens-studio`.
3. Βάλε permission mode «Accept edits» και γράψε (όπως είναι):
   > Clone https://github.com/leankaranet-maker/noscreens-studio into this folder (the folder itself, not a subfolder), then read CLAUDE.md and SETUP.md and follow them. I've never used this before, so before each install tell me in one line what it is.
4. Αν ανοίξει παράθυρο του GitHub για σύνδεση, συνδέσου. Το Claude κάνει την εγκατάσταση και σου κάνει μερικές ερωτήσεις.

## Κάθε μέρα

Γράφεις κάτι σαν «Φτιάξε μου 5 Shorts για αύριο» ή «3 για το avatar με θέμα τις διακοπές». Το Claude σου δείχνει
πρώτα τα hooks, μετά τα previews, και στο τέλος τον πίνακα για το Metricool. Τα τελικά είναι στο `out/`.

## Για τον Λέανδρο

Οι αλλαγές που κάνεις εδώ (push) τις παίρνει αυτόματα στην αρχή κάθε session (`git pull`). Οι διορθώσεις της Εύας
γράφονται στο `guides/08-house-rules.md` και στο `studio.json`, που δεν συγκρούονται με τα δικά σου.
Βασισμένο στο δικό σου pipeline για AI-voice Shorts (claude-edit-yt, guide 13 §9b) και στο shorts-kit.
