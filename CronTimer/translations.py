# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-2.0-only
# CronTimer - cron scheduler and script runner for Enigma2
# Copyright (C) 2026 shark79
#
# This program is free software; you can redistribute it and/or modify it
# under the terms of the GNU General Public License version 2 as published
# by the Free Software Foundation.  It is distributed in the hope that it
# will be useful, but WITHOUT ANY WARRANTY; without even the implied
# warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# file COPYING for details.
# Columns: en, de, fr, it, ro, hu
LANGS = ("en", "de", "fr", "it", "ro", "hu")

TABLE = [
 # --- main screen
 ("OK: on/off   MENU: crond/settings   INFO: run now   BLUE: scripts",
  "OK: an/aus   MENU: crond/Einstellungen   INFO: jetzt ausführen   BLAU: Skripte",
  "OK : activer/désactiver   MENU : crond/réglages   INFO : exécuter   BLEU : scripts",
  "OK: attiva/disattiva   MENU: crond/impostazioni   INFO: esegui ora   BLU: script",
  "OK: pornit/oprit   MENU: crond/setări   INFO: rulează acum   ALBASTRU: scripturi",
  "OK: be/ki   MENU: crond/beállítások   INFO: futtatás most   KÉK: szkriptek"),
 ("Delete", "Löschen", "Supprimer", "Elimina", "Șterge", "Törlés"),
 ("Add", "Hinzufügen", "Ajouter", "Aggiungi", "Adaugă", "Hozzáadás"),
 ("Edit", "Bearbeiten", "Modifier", "Modifica", "Editează", "Szerkesztés"),
 ("Scripts", "Skripte", "Scripts", "Script", "Scripturi", "Szkriptek"),
 ("Delete '%s'?", "'%s' löschen?", "Supprimer « %s » ?", "Eliminare '%s'?",
  "Ștergi '%s'?", "Törli a(z) '%s' elemet?"),
 ("Save failed: %s", "Speichern fehlgeschlagen: %s", "Échec de l'enregistrement : %s",
  "Salvataggio non riuscito: %s", "Salvarea a eșuat: %s", "A mentés sikertelen: %s"),
 ("Timer", "Timer", "Minuteur", "Timer", "Temporizator", "Időzítő"),
 # --- actions
 ("Zap to channel", "Auf Sender umschalten", "Changer de chaîne", "Cambia canale",
  "Schimbă canalul", "Csatornaváltás"),
 ("Go to standby", "In Standby gehen", "Passer en veille", "Vai in standby",
  "Treci în standby", "Készenléti módba lépés"),
 ("Wake up from standby", "Aus Standby aufwecken", "Sortir de veille",
  "Riattiva dallo standby", "Trezește din standby", "Felébresztés készenlétből"),
 ("Deep standby (shutdown)", "Deep-Standby (Herunterfahren)", "Veille profonde (arrêt)",
  "Deep standby (spegnimento)", "Deep standby (oprire)", "Mély készenlét (leállítás)"),
 ("Restart GUI", "GUI neu starten", "Redémarrer l'interface", "Riavvia GUI",
  "Repornește GUI", "Felület újraindítása"),
 ("Run shell command", "Shell-Befehl ausführen", "Exécuter une commande shell",
  "Esegui comando shell", "Rulează comandă shell", "Shell-parancs futtatása"),
 ("Show message", "Meldung anzeigen", "Afficher un message", "Mostra messaggio",
  "Afișează mesaj", "Üzenet megjelenítése"),
 # --- wizard
 ("Name", "Name", "Nom", "Nome", "Nume", "Név"),
 ("Action", "Aktion", "Action", "Azione", "Acțiune", "Művelet"),
 ("Service reference", "Service-Referenz", "Référence du service",
  "Riferimento del servizio", "Referință serviciu", "Szolgáltatás-hivatkozás"),
 ("Shell command", "Shell-Befehl", "Commande shell", "Comando shell",
  "Comandă shell", "Shell-parancs"),
 ("Message text", "Meldungstext", "Texte du message", "Testo del messaggio",
  "Text mesaj", "Üzenet szövege"),
 ("Invalid cron expression: %s", "Ungültiger Cron-Ausdruck: %s",
  "Expression cron invalide : %s", "Espressione cron non valida: %s",
  "Expresie cron invalidă: %s", "Érvénytelen cron-kifejezés: %s"),
 # --- scripts
 ("Scripts in %s", "Skripte in %s", "Scripts dans %s", "Script in %s",
  "Scripturi în %s", "Szkriptek: %s"),
 ("OK: test-run script   (%d found)", "OK: Skript testen   (%d gefunden)",
  "OK : tester le script   (%d trouvé(s))", "OK: prova script   (%d trovati)",
  "OK: testează scriptul   (%d găsite)", "OK: szkript tesztelése   (%d találat)"),
 ("Close", "Schließen", "Fermer", "Chiudi", "Închide", "Bezárás"),
 ("Use in timer", "Im Timer nutzen", "Utiliser dans un minuteur", "Usa nel timer",
  "Folosește în temporizator", "Használat időzítőben"),
 ("Folder", "Ordner", "Dossier", "Cartella", "Dosar", "Mappa"),
 ("Run %s now?", "%s jetzt ausführen?", "Exécuter %s maintenant ?", "Eseguire %s ora?",
  "Rulezi %s acum?", "Futtatja most: %s?"),
 ("Running %s ... (EXIT to abort)", "%s läuft ... (EXIT zum Abbrechen)",
  "Exécution de %s ... (EXIT pour annuler)", "Esecuzione di %s ... (EXIT per annullare)",
  "Se rulează %s ... (EXIT pentru anulare)", "%s fut ... (EXIT: megszakítás)"),
 ("(no output)", "(keine Ausgabe)", "(aucune sortie)", "(nessun output)",
  "(fără ieșire)", "(nincs kimenet)"),
 ("%s  [exit %s]", "%s  [Exit-Code %s]", "%s  [code de sortie %s]",
  "%s  [codice di uscita %s]", "%s  [cod de ieșire %s]", "%s  [kilépési kód %s]"),
 # --- folder picker
 ("Select folder", "Ordner wählen", "Choisir un dossier", "Seleziona cartella",
  "Alege dosarul", "Mappa kiválasztása"),
 ("Select this folder", "Diesen Ordner wählen", "Choisir ce dossier",
  "Seleziona questa cartella", "Alege acest dosar", "Ezt a mappát választom"),
 ("Shortcuts", "Schnellzugriff", "Raccourcis", "Scorciatoie", "Scurtături",
  "Gyorshivatkozások"),
 ("Folder: %s", "Ordner: %s", "Dossier : %s", "Cartella: %s", "Dosar: %s", "Mappa: %s"),
 # --- settings
 ("Settings", "Einstellungen", "Réglages", "Impostazioni", "Setări", "Beállítások"),
 ("Language", "Sprache", "Langue", "Lingua", "Limbă", "Nyelv"),
 ("Font size", "Schriftgröße", "Taille de police", "Dimensione carattere",
  "Dimensiune font", "Betűméret"),
 ("Script folder", "Skript-Ordner", "Dossier des scripts", "Cartella degli script",
  "Dosar scripturi", "Szkriptmappa"),
 ("Automatic (box language)", "Automatisch (Receiver-Sprache)",
  "Automatique (langue du récepteur)", "Automatica (lingua del ricevitore)",
  "Automat (limba receptorului)", "Automatikus (készülék nyelve)"),
 ("Normal", "Normal", "Normale", "Normale", "Normal", "Normál"),
 ("Large", "Groß", "Grande", "Grande", "Mare", "Nagy"),
 ("Extra large", "Sehr groß", "Très grande", "Molto grande", "Foarte mare", "Extra nagy"),
 ("Huge", "Riesig", "Énorme", "Enorme", "Uriaș", "Hatalmas"),
 ("OK: change setting", "OK: Einstellung ändern", "OK : modifier le réglage",
  "OK: modifica impostazione", "OK: modifică setarea", "OK: beállítás módosítása"),
 # --- schedule editor
 ("Schedule", "Zeitplan", "Planification", "Pianificazione", "Programare", "Ütemezés"),
 ("Preset", "Vorlage", "Préréglage", "Preimpostazione", "Presetare", "Előbeállítás"),
 ("Minute", "Minute", "Minute", "Minuto", "Minut", "Perc"),
 ("Hour", "Stunde", "Heure", "Ora", "Oră", "Óra"),
 ("Day of month", "Tag des Monats", "Jour du mois", "Giorno del mese",
  "Ziua lunii", "A hónap napja"),
 ("Month", "Monat", "Mois", "Mese", "Lună", "Hónap"),
 ("Day of week", "Wochentag", "Jour de la semaine", "Giorno della settimana",
  "Ziua săptămânii", "A hét napja"),
 ("Custom (use the fields below)", "Benutzerdefiniert (Felder unten)",
  "Personnalisé (champs ci-dessous)", "Personalizzato (campi sotto)",
  "Personalizat (câmpurile de mai jos)", "Egyéni (az alábbi mezők)"),
 ("Every minute", "Jede Minute", "Chaque minute", "Ogni minuto",
  "În fiecare minut", "Minden percben"),
 ("Hourly (at :00)", "Stündlich (zur vollen Stunde)", "Toutes les heures (à :00)",
  "Ogni ora (alle :00)", "Din oră în oră (la :00)", "Óránként (egész órakor)"),
 ("Daily at 03:00", "Täglich um 03:00", "Tous les jours à 03:00",
  "Ogni giorno alle 03:00", "Zilnic la 03:00", "Naponta 03:00-kor"),
 ("Mon-Fri at 07:30", "Mo-Fr um 07:30", "Lun-Ven à 07:30", "Lun-Ven alle 07:30",
  "Lun-Vin la 07:30", "Hét-Pén 07:30-kor"),
 ("Weekly, Monday 03:00", "Wöchentlich, Montag 03:00", "Chaque semaine, lundi 03:00",
  "Ogni settimana, lunedì 03:00", "Săptămânal, luni 03:00", "Hetente, hétfő 03:00"),
 ("Monthly, 1st at 03:00", "Monatlich, am 1. um 03:00", "Chaque mois, le 1er à 03:00",
  "Ogni mese, il 1° alle 03:00", "Lunar, pe 1 la 03:00", "Havonta, 1-jén 03:00-kor"),
 ("Every %s minutes", "Alle %s Minuten", "Toutes les %s minutes", "Ogni %s minuti",
  "La fiecare %s minute", "%s percenként"),
 ("At minute %s", "Bei Minute %s", "À la minute %s", "Al minuto %s",
  "La minutul %s", "%s. percben"),
 ("Every hour", "Jede Stunde", "Chaque heure", "Ogni ora", "În fiecare oră",
  "Minden órában"),
 ("Every %s hours", "Alle %s Stunden", "Toutes les %s heures", "Ogni %s ore",
  "La fiecare %s ore", "%s óránként"),
 ("At %s:xx", "Um %s:xx", "À %s:xx", "Alle %s:xx", "La %s:xx", "%s:xx-kor"),
 ("Every day of the month", "Jeden Tag des Monats", "Chaque jour du mois",
  "Ogni giorno del mese", "În fiecare zi a lunii", "A hónap minden napján"),
 ("Day %s", "Tag %s", "Jour %s", "Giorno %s", "Ziua %s", "%s. nap"),
 ("Every month", "Jeden Monat", "Chaque mois", "Ogni mese", "În fiecare lună",
  "Minden hónapban"),
 ("Every day of the week", "Jeden Wochentag", "Chaque jour de la semaine",
  "Ogni giorno della settimana", "În fiecare zi a săptămânii", "A hét minden napján"),
 ("Monday to Friday", "Montag bis Freitag", "Du lundi au vendredi",
  "Dal lunedì al venerdì", "De luni până vineri", "Hétfőtől péntekig"),
 ("Weekend (Sat, Sun)", "Wochenende (Sa, So)", "Week-end (sam, dim)",
  "Fine settimana (sab, dom)", "Weekend (sâm, dum)", "Hétvége (szo, vas)"),
 ("Monday", "Montag", "lundi", "lunedì", "luni", "hétfő"),
 ("Tuesday", "Dienstag", "mardi", "martedì", "marți", "kedd"),
 ("Wednesday", "Mittwoch", "mercredi", "mercoledì", "miercuri", "szerda"),
 ("Thursday", "Donnerstag", "jeudi", "giovedì", "joi", "csütörtök"),
 ("Friday", "Freitag", "vendredi", "venerdì", "vineri", "péntek"),
 ("Saturday", "Samstag", "samedi", "sabato", "sâmbătă", "szombat"),
 ("Sunday", "Sonntag", "dimanche", "domenica", "duminică", "vasárnap"),
 ("Sun", "So", "dim", "dom", "dum", "vas"),
 ("Mon", "Mo", "lun", "lun", "lun", "hét"),
 ("Tue", "Di", "mar", "mar", "mar", "ked"),
 ("Wed", "Mi", "mer", "mer", "mie", "sze"),
 ("Thu", "Do", "jeu", "gio", "joi", "csü"),
 ("Fri", "Fr", "ven", "ven", "vin", "pén"),
 ("Sat", "Sa", "sam", "sab", "sâm", "szo"),
 ("Jan", "Jan", "janv.", "gen", "ian", "jan"),
 ("Feb", "Feb", "févr.", "feb", "feb", "feb"),
 ("Mar", "Mär", "mars", "mar", "mar", "márc"),
 ("Apr", "Apr", "avr.", "apr", "apr", "ápr"),
 ("May", "Mai", "mai", "mag", "mai", "máj"),
 ("Jun", "Jun", "juin", "giu", "iun", "jún"),
 ("Jul", "Jul", "juil.", "lug", "iul", "júl"),
 ("Aug", "Aug", "août", "ago", "aug", "aug"),
 ("Sep", "Sep", "sept.", "set", "sep", "szept"),
 ("Oct", "Okt", "oct.", "ott", "oct", "okt"),
 ("Nov", "Nov", "nov.", "nov", "nov", "nov"),
 ("Dec", "Dez", "déc.", "dic", "dec", "dec"),
 ("Custom: %s", "Benutzerdefiniert: %s", "Personnalisé : %s", "Personalizzato: %s",
  "Personalizat: %s", "Egyéni: %s"),
 ("LEFT/RIGHT: change   OK: pick from list",
  "LINKS/RECHTS: ändern   OK: aus Liste wählen",
  "GAUCHE/DROITE : changer   OK : choisir dans la liste",
  "SINISTRA/DESTRA: cambia   OK: scegli dalla lista",
  "STÂNGA/DREAPTA: schimbă   OK: alege din listă",
  "BAL/JOBB: módosítás   OK: választás listából"),
 ("Cancel", "Abbrechen", "Annuler", "Annulla", "Anulează", "Mégse"),
 ("Save", "Speichern", "Enregistrer", "Salva", "Salvează", "Mentés"),
 ("Type cron text", "Cron-Text eingeben", "Saisir le texte cron", "Inserisci testo cron",
  "Introdu text cron", "Cron szöveg megadása"),
 ("Cron: min hour dom mon dow", "Cron: Min Std Tag Mon Wochentag",
  "Cron : min heure jour mois jour-sem.", "Cron: min ora giorno mese g.sett.",
  "Cron: min oră zi lună zi-săpt.", "Cron: perc óra nap hónap hét napja"),
 ("Invalid: %s", "Ungültig: %s", "Invalide : %s", "Non valido: %s", "Invalid: %s",
  "Érvénytelen: %s"),
 ("Cron:", "Cron:", "Cron :", "Cron:", "Cron:", "Cron:"),
 ("Next runs:", "Nächste Ausführungen:", "Prochaines exécutions :",
  "Prossime esecuzioni:", "Următoarele rulări:", "Következő futások:"),
 ("never", "nie", "jamais", "mai", "niciodată", "soha"),
 # --- description text
 ("Every hour at minute %s", "Jede Stunde bei Minute %s", "Chaque heure à la minute %s",
  "Ogni ora al minuto %s", "În fiecare oră la minutul %s",
  "Minden órában a(z) %s. percben"),
 ("Every %s hours at minute %s", "Alle %s Stunden bei Minute %s",
  "Toutes les %s heures à la minute %s", "Ogni %s ore al minuto %s",
  "La fiecare %s ore, la minutul %s", "%s óránként, a(z) %s. percben"),
 ("At %s", "Um %s", "À %s", "Alle %s", "La %s", "%s-kor"),
 ("Minute %s, hour %s", "Minute %s, Stunde %s", "Minute %s, heure %s",
  "Minuto %s, ora %s", "Minutul %s, ora %s", "Perc: %s, óra: %s"),
 ("Mon-Fri", "Mo-Fr", "lun-ven", "lun-ven", "luni-vineri", "hétfő-péntek"),
 ("day %s of the month", "Tag %s des Monats", "le jour %s du mois",
  "il giorno %s del mese", "ziua %s a lunii", "a hónap %s. napja"),
 ("in %s", "im %s", "en %s", "in %s", "în %s", "%s hónapban"),
 ("every day", "jeden Tag", "tous les jours", "ogni giorno", "în fiecare zi", "minden nap"),
 ("or", "oder", "ou", "o", "sau", "vagy"),
 ("Invalid expression", "Ungültiger Ausdruck", "Expression invalide",
  "Espressione non valida", "Expresie invalidă", "Érvénytelen kifejezés"),
 ("Schedule actions with cron expressions, test scripts",
  "Aktionen per Cron-Ausdruck planen, Skripte testen",
  "Planifier des actions avec cron, tester des scripts",
  "Pianifica azioni con espressioni cron, testa script",
  "Programează acțiuni cu expresii cron, testează scripturi",
  "Műveletek ütemezése cron-kifejezéssel, szkriptek tesztelése"),
 ("Also save in system crontab?", "Auch in der System-Crontab speichern?",
  "Enregistrer aussi dans la crontab système ?", "Salvare anche nella crontab di sistema?",
  "Salvezi și în crontab-ul sistemului?", "Mentés a rendszer crontabba is?"),
 ("Crontab update failed: %s", "Crontab-Aktualisierung fehlgeschlagen: %s",
  "Échec de la mise à jour de la crontab : %s",
  "Aggiornamento della crontab non riuscito: %s",
  "Actualizarea crontab a eșuat: %s", "A crontab frissítése sikertelen: %s"),
 ("Cron Timer", "Cron-Timer", "Minuteur Cron", "Timer Cron", "Cron Timer", "Cron időzítő"),
 ("Cron service", "Cron-Dienst", "Service cron", "Servizio cron", "Serviciu cron",
  "Cron szolgáltatás"),
 ("Start crond", "crond starten", "Démarrer crond", "Avvia crond", "Pornește crond",
  "crond indítása"),
 ("Stop crond", "crond stoppen", "Arrêter crond", "Ferma crond", "Oprește crond",
  "crond leállítása"),
 ("Status (crontab -l)", "Status (crontab -l)", "Statut (crontab -l)", "Stato (crontab -l)",
  "Stare (crontab -l)", "Állapot (crontab -l)"),
 ("crond: running (PID %s)", "crond: läuft (PID %s)", "crond : en cours d'exécution (PID %s)",
  "crond: in esecuzione (PID %s)", "crond: rulează (PID %s)", "crond: fut (PID %s)"),
 ("crond: not running", "crond: läuft nicht", "crond : arrêté", "crond: non in esecuzione",
  "crond: nu rulează", "crond: nem fut"),
 ("Details", "Details", "Détails", "Dettagli", "Detalii", "Részletek"),
 ("running", "läuft", "actif", "attivo", "rulează", "fut"),
 ("stopped", "gestoppt", "arrêté", "fermo", "oprit", "leállítva"),
 ("Disabled", "Deaktiviert", "Désactivé", "Disattivato", "Dezactivat", "Letiltva"),
 ("No timers yet. Press GREEN to add one.",
  "Noch keine Timer. Mit GRÜN hinzufügen.",
  "Aucun minuteur. Appuyez sur VERT pour en ajouter.",
  "Nessun timer. Premi VERDE per aggiungerne uno.",
  "Niciun temporizator. Apasă VERDE pentru a adăuga.",
  "Még nincs időzítő. Hozzáadás: ZÖLD."),
 ("Screen size", "Bildschirmgröße", "Taille de l'écran", "Dimensione schermo",
  "Dimensiune ecran", "Képernyőméret"),
 ("Automatic (%s)", "Automatisch (%s)", "Automatique (%s)", "Automatica (%s)",
  "Automat (%s)", "Automatikus (%s)"),
 ("Edit name and action", "Name und Aktion bearbeiten", "Modifier le nom et l'action",
  "Modifica nome e azione", "Editează numele și acțiunea", "Név és művelet szerkesztése"),
 ("About", "Info", "À propos", "Informazioni", "Despre", "Névjegy"),
 ("Cron scheduler and script runner for Enigma2",
  "Cron-Zeitplaner und Skript-Starter für Enigma2",
  "Planificateur cron et lanceur de scripts pour Enigma2",
  "Pianificatore cron ed esecutore di script per Enigma2",
  "Planificator cron și lansator de scripturi pentru Enigma2",
  "Cron ütemező és szkriptfuttató az Enigma2-höz"),
 ("Idea, design and testing", "Idee, Design und Tests", "Idée, conception et tests",
  "Idea, progetto e test", "Idee, design și testare", "Ötlet, tervezés és tesztelés"),
 ("Code written with Claude", "Code geschrieben mit Claude",
  "Code écrit avec Claude", "Codice scritto con Claude",
  "Cod scris cu Claude", "A kód Claude segítségével készült"),
 ("License", "Lizenz", "Licence", "Licenza", "Licență", "Licenc"),
 ("Free software, provided without any warranty.",
  "Freie Software, ohne jegliche Gewährleistung.",
  "Logiciel libre, fourni sans aucune garantie.",
  "Software libero, fornito senza alcuna garanzia.",
  "Software liber, oferit fără nicio garanție.",
  "Szabad szoftver, jótállás nélkül."),
 ("Version", "Version", "Version", "Versione", "Versiune", "Verzió"),
 ("Yes", "Ja", "Oui", "Sì", "Da", "Igen"),
 ("No", "Nein", "Non", "No", "Nu", "Nem"),
 ("OK: select   EXIT: cancel", "OK: auswählen   EXIT: abbrechen", "OK : choisir   EXIT : annuler",
  "OK: seleziona   EXIT: annulla", "OK: alege   EXIT: anulează", "OK: kiválaszt   EXIT: mégse"),
 ('Update plugin', 'Plugin aktualisieren', 'Mettre à jour le plugin', 'Aggiorna plugin', 'Actualizează pluginul', 'Bővítmény frissítése'),
 ('Checking for updates ...', 'Suche nach Updates ...', 'Recherche de mises à jour ...', 'Ricerca aggiornamenti ...', 'Se caută actualizări ...', 'Frissítések keresése ...'),
 ('Installed: %s   Available: %s\n\nInstall the update now?', 'Installiert: %s   Verfügbar: %s\n\nUpdate jetzt installieren?', 'Installée : %s   Disponible : %s\n\nInstaller la mise à jour maintenant ?', "Installata: %s   Disponibile: %s\n\nInstallare ora l'aggiornamento?", 'Instalat: %s   Disponibil: %s\n\nInstalezi actualizarea acum?', 'Telepítve: %s   Elérhető: %s\n\nTelepíti most a frissítést?'),
 ('The plugin is up to date (version %s).', 'Das Plugin ist aktuell (Version %s).', 'Le plugin est à jour (version %s).', 'Il plugin è aggiornato (versione %s).', 'Pluginul este la zi (versiunea %s).', 'A bővítmény naprakész (%s verzió).'),
 ('Update check failed. Is the receiver online?', 'Update-Prüfung fehlgeschlagen. Ist der Receiver online?', 'Échec de la recherche. Le récepteur est-il en ligne ?', 'Controllo non riuscito. Il ricevitore è online?', 'Verificarea a eșuat. Receiverul este online?', 'A keresés sikertelen. A vevő online van?'),
 ('No installable .ipk was found in the release.', 'Im Release wurde keine installierbare .ipk gefunden.', 'Aucun fichier .ipk installable dans la version.', 'Nessun file .ipk installabile nella release.', 'Nu s-a găsit niciun .ipk instalabil în release.', 'A kiadásban nincs telepíthető .ipk.'),
 ('Update installed. Restart the GUI now?', 'Update installiert. GUI jetzt neu starten?', "Mise à jour installée. Redémarrer l'interface ?", 'Aggiornamento installato. Riavviare la GUI?', 'Actualizare instalată. Repornești GUI acum?', 'A frissítés telepítve. Újraindítja a GUI-t?'),
 ('Update failed. See the output for details.', 'Update fehlgeschlagen. Details in der Ausgabe.', 'Échec de la mise à jour. Voir la sortie.', "Aggiornamento non riuscito. Vedi l'output.", 'Actualizarea a eșuat. Vezi detaliile.', 'A frissítés sikertelen. Lásd a kimenetet.'),
 ('no active timers', 'keine aktiven Timer', 'aucun minuteur actif', 'nessun timer attivo', 'niciun timer activ', 'nincs aktív időzítő'),
 # --- restart receiver, recording option
 ("Restart receiver", "Receiver neu starten", "Redémarrer le récepteur", "Riavvia ricevitore", "Repornește receiverul", "Vevő újraindítása"),
 ("If a recording is running", "Wenn eine Aufnahme läuft", "Si un enregistrement est en cours", "Se è in corso una registrazione", "Dacă o înregistrare este în curs", "Ha felvétel van folyamatban"),
 ("Always run", "Immer ausführen", "Toujours exécuter", "Esegui sempre", "Rulează întotdeauna", "Futtatás mindig"),
 ("Skip while recording", "Bei Aufnahme überspringen", "Ignorer si enregistrement", "Salta se registra", "Omite la înregistrare", "Felvételkor kihagyás"),
 ("Postpone while recording", "Bei Aufnahme verschieben", "Reporter si enregistrement", "Rinvia se registra", "Amână la înregistrare", "Felvételkor halasztás"),
]

TR = {}
for _row in TABLE:
    if len(_row) == len(LANGS):
        for _lang, _txt in zip(LANGS[1:], _row[1:]):
            TR.setdefault(_lang, {})[_row[0]] = _txt


# ---------------------------------------------------------------- locale.txt
# Additional languages live in locale.txt ("[xx]" sections of "N|text" lines,
# N = 1-based position in TABLE).  Only the section of the language in use
# is parsed, and only once.
import io
import os

EXTRA_LANGS = ("es", "pt", "nl", "pl", "cs", "sk", "sl", "hr", "da", "sv", "no",
               "fi", "et", "is", "lv", "lt", "tr", "el", "sq", "bg", "ru", "uk",
               "mk", "sr", "mt", "ga", "ar")
ALIASES = {"nb": "no", "nn": "no", "cz": "cs", "gr": "el", "ua": "uk",
           "se": "sv", "dk": "da", "ee": "et", "si": "sl", "bs": "hr"}
RTL_LANGS = ("ar",)
_KEYS = [row[0] for row in TABLE]
_LOCALE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "locale.txt")


def normalize(code):
    code = (code or "en")[:2].lower()
    return ALIASES.get(code, code)


def load_extra(lang):
    """Parse the section of one extra language into TR[lang] (cached)."""
    if lang in TR or lang not in EXTRA_LANGS:
        return
    table = {}
    TR[lang] = table
    try:
        with io.open(_LOCALE, "r", encoding="utf-8") as f:
            inside = False
            for line in f:
                line = line.rstrip("\r\n")
                if line.startswith("["):
                    if inside:
                        break
                    inside = (line == "[%s]" % lang)
                    continue
                if not inside or "|" not in line:
                    continue
                num, txt = line.split("|", 1)
                txt = txt.replace("\\n", "\n")
                try:
                    i = int(num) - 1
                except ValueError:
                    continue
                if 0 <= i < len(_KEYS):
                    if str is bytes:  # Python 2
                        txt = txt.encode("utf-8")
                    table[_KEYS[i]] = txt
    except Exception:
        pass


def translate(lang, s):
    lang = normalize(lang)
    if lang == "en":
        return s
    if lang in EXTRA_LANGS:
        load_extra(lang)
    return TR.get(lang, {}).get(s, s)


def is_rtl(lang):
    return normalize(lang) in RTL_LANGS
