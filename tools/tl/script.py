# Final English script (from the translation doc). Box -> (speaker, text)
DIALOGUE = {
 0:("Aldo","Sensei... the dojo... It was the Neo Black Warriors..."),
 1:("Aldo","Their boss, Jim... he plans to use them to take over the city..."),
 2:("Hiruko","Jim is the older brother of Willy, the man you defeated three years ago."),
 3:("Hiruko","But it seems the real fight is yet to come..."),
 4:("Hiruko","A man who holds a Rosetta Stone awaits you in China. Go to him!"),
 5:("Chin","So, the Double Dragons have come at last!"),
 6:("Chin","My name is Chin Seimei!"),
 7:("Chin","My older brother, Chin Taimei, fell before your Sosetsuken."),
 8:("Chin","But I'll show you the secret art of Moko Gazanken!"),
 9:("Chin","To think you could overcome my Moko Gazanken... Take the Rosetta Stone."),
 10:("Chin","But take me with you! I can't have you dying before we fight once more."),
 11:("Hiruko","So, you've found the first Rosetta Stone. The next lies in Japan. You'd best be on your way."),
 12:("Ranzou","You managed to defeat my pupils and reach me... Who are you!?"),
 13:("Ranzou","Name yourself, or become rust on my blade!"),
 14:("Ranzou","I shall hand over the stone. I see I still have much to learn."),
 15:("Ranzou","Would you allow me to accompany you? I humbly ask this of you!"),
 16:("Hiruko","Two Rosetta Stones already... Looks like I chose well indeed."),
 17:("Hiruko","Next stop is Rome. Word is, that's where we'll find what we need for Egypt."),
 18:("Hiruko","He had a map of the pyramid! As for the last stone..."),
 19:("Hiruko","The truth is... I've had it all along. Alright, I'll come along too."),
 20:("Hiruko","Only I can open the pyramid's door, you see. Hee~hee~hee!"),
 21:("Hiruko","The fourth Rosetta Stone lies hidden deep inside."),
 22:("Hiruko","If we fail to get it, all our hard work will have been for nothing!"),
 23:("Hiruko","Now go, and do your best!"),
 24:("Hiruko","Tricked into fighting my battles... You are truly hopeless fools!"),
 25:("Hiruko","And thanks to you fools, I had a free ride on this journey!"),
 26:("Hiruko","The treasure resting in Cleopatra's tomb is all mine! Hee~hee~hee!"),
 27:("Hiruko","N-no... Impossible... My treasure..."),
}

# Story screens (descriptor index in the $CAF6 table) -> (heading or None, [paragraphs])
SCREENS = {
 4:  (None, ["Billy and Jimmy set out on a journey to perfect the Sosetsuken."]),
 5:  (None, ["Billy set out on a journey to perfect the Sosetsuken."]),
 6:  (None, ["Two years later, the Sosetsuken was perfected.", "On the road home, he met a fortune teller named Hiruko."]),
 8:  (None, ["The heroes who claimed Cleopatra's treasure gave it to children in need all over the world."]),
 9:  ("BILLY LEE", ["He goes on to spread the Sosetsuken across the world with his older brother Jimmy."]),
 10: ("JIMMY LEE", ["Together with Billy, he trains a new generation of Sosetsuken masters."]),
 11: ("CHIN SEIMEI", ["He returns to his homeland of China to master Shaolin kung fu."]),
 12: ("RANZOU YAGYU", ["He returns to Japan to challenge his archenemies, the Koga ninja."]),
 13: (None, ["When the three Rosetta Stones come together, the mightiest of powers will change the world..."]),
}
# 2-player ending when one brother has died (new screens, 2026-12-09). Shown instead of E3/E4.
ENDING_ALONE = {
 9:  ("BILLY LEE", ["With the spirit of his older brother Jimmy at his side, he spreads the Sosetsuken across the world."]),  # E3b, Jimmy fell
 10: ("JIMMY LEE", ["With the spirit of his younger brother Billy at his side, he spreads the Sosetsuken across the world."]), # E4b, Billy fell
}
HIRUKO_LABEL = "Hiruko"          # name label on the Hiruko picture screen (descriptor 7)
HIRUKO_SPEECH = [                # drawer screens 3 and 4 (O4, O5); quoted because it's a cutscene
 "\"Whoever unravels the mystery of Egypt will be the world's strongest warrior. But first, you'll need the three Rosetta Stones.\"",
 "\"Mind you, no one's ever come back alive... Hee~hee~hee...\"",
]

# 2-player version of screen 6 (loaded by a new branch at $F65B)
SCREEN6_2P = (None, ["Two years later, the Sosetsuken was perfected.", "On the road home, they met a fortune teller named Hiruko."])
