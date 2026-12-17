"""Aptitude question bank (4 questions per topic, every answer worked out by hand).

Format:  (question text, [option A, B, C, D], index of correct option, explanation)
To add more questions: append a tuple to the right topic list and restart the backend.
New questions are inserted automatically; existing ones are left alone.
"""

QUESTIONS = {
    # ---------------------------------------------------------------- QUANT
    "percentages": [
        ("What is 20% of 350?", ["60", "70", "75", "80"], 1, "20/100 x 350 = 70."),
        ("A number increased by 20% becomes 360. What is the number?", ["280", "300", "320", "340"], 1, "Number x 1.2 = 360, so number = 360 / 1.2 = 300."),
        ("A price of 200 is decreased by 25% and then increased by 20%. What is the final price?", ["170", "175", "180", "190"], 2, "After 25% cut: 150. After 20% rise: 150 x 1.2 = 180."),
        ("In an exam, 40% of 500 students failed. How many passed?", ["200", "250", "300", "350"], 2, "Passed = 60% of 500 = 300."),
    ],
    "profit-loss": [
        ("An article bought for 250 is sold for 300. What is the profit percentage?", ["15%", "20%", "25%", "30%"], 1, "Profit = 50. 50 / 250 x 100 = 20%."),
        ("A trader sells an item for 600 at a 20% profit. What was the cost price?", ["450", "480", "500", "520"], 2, "CP x 1.2 = 600, so CP = 500."),
        ("A bag is marked at 1000 and sold at a 15% discount. What is the selling price?", ["800", "850", "865", "900"], 1, "SP = 1000 x 0.85 = 850."),
        ("An item is sold for 540 at a 10% loss. What was its cost price?", ["550", "580", "600", "650"], 2, "CP x 0.9 = 540, so CP = 600."),
    ],
    "interest": [
        ("What is the simple interest on 4000 at 5% per year for 2 years?", ["200", "400", "420", "500"], 1, "SI = 4000 x 5 x 2 / 100 = 400."),
        ("What is the compound interest on 2000 at 10% per year for 2 years?", ["400", "410", "420", "440"], 2, "Amount = 2000 x 1.1 x 1.1 = 2420. CI = 2420 - 2000 = 420."),
        ("A sum of money doubles itself in 5 years at simple interest. What is the rate per year?", ["10%", "15%", "20%", "25%"], 2, "SI = P in 5 years, so P x R x 5 / 100 = P, giving R = 20%."),
        ("A sum earns 960 simple interest in 3 years at 8% per year. What is the sum?", ["3000", "3500", "4000", "4500"], 2, "P = 960 x 100 / (8 x 3) = 4000."),
    ],
    "ratio-proportion": [
        ("200 is divided in the ratio 3 : 2. What is the larger share?", ["100", "110", "120", "130"], 2, "Total parts = 5. Larger share = 200 x 3/5 = 120."),
        ("If a : b = 2 : 3 and b : c = 4 : 5, what is a : c?", ["2 : 5", "8 : 15", "3 : 5", "4 : 5"], 1, "Make b equal: a:b = 8:12 and b:c = 12:15. So a:c = 8:15."),
        ("The ratio of boys to girls in a class is 3 : 4. There are 28 students. How many girls are there?", ["12", "14", "16", "18"], 2, "One part = 28 / 7 = 4. Girls = 4 x 4 = 16."),
        ("If 5 pens cost 60, what do 8 pens cost?", ["84", "90", "96", "100"], 2, "One pen = 12. 8 pens = 96."),
    ],
    "time-work": [
        ("A can finish a job in 12 days and B in 6 days. How many days will they take together?", ["3", "4", "5", "6"], 1, "Rate = 1/12 + 1/6 = 3/12 = 1/4 per day, so 4 days."),
        ("8 men build a wall in 15 days. How many days will 10 men take?", ["10", "12", "14", "16"], 1, "8 x 15 = 120 man-days. 120 / 10 = 12 days."),
        ("A can do a job in 20 days. What fraction of the job is left after A works for 5 days?", ["1/4", "1/2", "3/4", "4/5"], 2, "5 days = 5/20 = 1/4 done. Remaining = 3/4."),
        ("A and B together finish a job in 10 days. A alone takes 15 days. How long does B alone take?", ["20 days", "25 days", "30 days", "35 days"], 2, "1/B = 1/10 - 1/15 = 1/30. So 30 days."),
    ],
    "speed-distance": [
        ("Convert 90 km/h into m/s.", ["20", "25", "30", "36"], 1, "90 x 5/18 = 25 m/s."),
        ("A man goes 60 km at 30 km/h and returns 60 km at 60 km/h. What is his average speed?", ["45 km/h", "40 km/h", "50 km/h", "35 km/h"], 1, "Average = 2 x 30 x 60 / (30 + 60) = 40 km/h."),
        ("A 150 m long train passes a pole in 10 seconds. What is its speed?", ["45 km/h", "50 km/h", "54 km/h", "60 km/h"], 2, "Speed = 150 / 10 = 15 m/s = 15 x 18/5 = 54 km/h."),
        ("Two people start from the same point in opposite directions at 4 km/h and 6 km/h. How far apart are they after 3 hours?", ["20 km", "24 km", "30 km", "36 km"], 2, "Relative speed = 10 km/h. Distance = 10 x 3 = 30 km."),
    ],
    "averages": [
        ("What is the average of 10, 20, 30 and 40?", ["20", "25", "30", "35"], 1, "Sum = 100. 100 / 4 = 25."),
        ("The average of four numbers is 15. Three of them are 10, 12 and 18. What is the fourth?", ["18", "20", "22", "24"], 1, "Total = 60. 10 + 12 + 18 = 40. Fourth = 20."),
        ("The average age of 5 students is 12 years. When the teacher is included the average becomes 14. How old is the teacher?", ["26", "24", "30", "32"], 1, "New total = 14 x 6 = 84. Old total = 60. Teacher = 24."),
        ("What is the average of the first 5 natural numbers?", ["2.5", "3", "3.5", "4"], 1, "(1 + 2 + 3 + 4 + 5) / 5 = 15 / 5 = 3."),
    ],
    "number-systems": [
        ("What is the HCF of 18 and 24?", ["3", "6", "9", "12"], 1, "18 = 2 x 3^2, 24 = 2^3 x 3. HCF = 2 x 3 = 6."),
        ("What is the LCM of 12 and 18?", ["24", "36", "54", "72"], 1, "12 = 2^2 x 3, 18 = 2 x 3^2. LCM = 2^2 x 3^2 = 36."),
        ("Which of these numbers is prime?", ["51", "57", "59", "63"], 2, "51 = 3 x 17, 57 = 3 x 19, 63 = 7 x 9. 59 has no divisor other than 1 and itself."),
        ("What is the smallest number divisible by 2, 3, 4 and 5?", ["30", "60", "90", "120"], 1, "LCM of 2, 3, 4, 5 = 4 x 3 x 5 = 60."),
    ],
    "probability": [
        ("A bag has 3 red and 7 blue balls. What is the probability of drawing a red ball?", ["1/3", "3/7", "3/10", "7/10"], 2, "Favourable = 3, total = 10, so 3/10."),
        ("One card is drawn from a standard 52-card pack. What is the probability that it is an ace?", ["1/52", "1/13", "1/4", "4/13"], 1, "4 aces in 52 cards = 4/52 = 1/13."),
        ("Two fair dice are rolled. What is the probability that the sum is 7?", ["1/12", "1/6", "1/9", "5/36"], 1, "Six pairs make 7: (1,6),(2,5),(3,4),(4,3),(5,2),(6,1). 6/36 = 1/6."),
        ("The probability of rain tomorrow is 0.3. What is the probability that it will not rain?", ["0.3", "0.5", "0.7", "1.3"], 2, "1 - 0.3 = 0.7."),
    ],
    "permutations-combinations": [
        ("In how many ways can 4 people stand in a line?", ["12", "16", "24", "32"], 2, "4! = 4 x 3 x 2 x 1 = 24."),
        ("In how many ways can 3 students be chosen from 6?", ["15", "18", "20", "30"], 2, "6C3 = (6 x 5 x 4) / (3 x 2 x 1) = 20."),
        ("How many different arrangements can be made from the letters of the word BOOK?", ["6", "12", "24", "8"], 1, "4 letters with O repeated twice: 4! / 2! = 12."),
        ("What is the value of 5P2?", ["10", "15", "20", "25"], 2, "5P2 = 5 x 4 = 20."),
    ],
    # -------------------------------------------------------------- LOGICAL
    "number-series": [
        ("Find the next term: 5, 10, 15, 20, ?", ["24", "25", "30", "35"], 1, "Add 5 each time."),
        ("Find the next term: 1, 4, 9, 16, ?", ["20", "24", "25", "36"], 2, "Perfect squares: 1^2, 2^2, 3^2, 4^2, 5^2 = 25."),
        ("Find the next term: 2, 6, 18, 54, ?", ["108", "148", "162", "216"], 2, "Multiply by 3 each time. 54 x 3 = 162."),
        ("Find the next term: 100, 91, 82, 73, ?", ["62", "63", "64", "65"], 2, "Subtract 9 each time. 73 - 9 = 64."),
    ],
    "coding-decoding": [
        ("If MAP is written as NBQ, how is RAT written?", ["QZS", "SBU", "SAU", "RBU"], 1, "Each letter moves one step forward: R->S, A->B, T->U."),
        ("If A = 1, B = 2, C = 3 and so on, what is the value of the word CAB?", ["5", "6", "7", "8"], 1, "3 + 1 + 2 = 6."),
        ("If TABLE is written as UBCMF, how is CHAIR written?", ["BGZHQ", "DIBIS", "DIBJS", "CIBJS"], 2, "Each letter moves +1: C->D, H->I, A->B, I->J, R->S."),
        ("If ROSE is coded as TQUG, how is LAMP coded?", ["MBNQ", "NCOR", "JYKN", "NCOS"], 1, "Each letter moves +2: L->N, A->C, M->O, P->R."),
    ],
    "blood-relations": [
        ("Pointing to a photograph, Ravi says 'She is the daughter of my father's only son.' How is she related to Ravi?", ["Sister", "Daughter", "Niece", "Mother"], 1, "Ravi's father's only son is Ravi himself, so she is Ravi's daughter."),
        ("B is the brother of A's mother. How is B related to A?", ["Father", "Uncle", "Cousin", "Grandfather"], 1, "Mother's brother is the maternal uncle."),
        ("P is Q's brother. Q is R's mother. How is P related to R?", ["Father", "Uncle", "Brother", "Nephew"], 1, "P is the brother of R's mother, so P is R's uncle."),
        ("Your father's mother's husband is your ...", ["Father", "Grandfather", "Uncle", "Great-grandfather"], 1, "Father's mother is your grandmother; her husband is your grandfather."),
    ],
    "directions": [
        ("A man walks 5 km East and then 12 km North. How far is he from the starting point?", ["17 km", "13 km", "15 km", "7 km"], 1, "Distance = sqrt(5^2 + 12^2) = sqrt(169) = 13 km."),
        ("A person facing East turns left. Which direction is he now facing?", ["South", "North", "West", "East"], 1, "Left of East is North."),
        ("In the morning Ravi stands facing the rising sun. In which direction does his shadow fall?", ["East", "North", "West", "South"], 2, "The sun is in the East, so the shadow falls opposite: West."),
        ("A man walks 10 m South, turns right and walks 10 m, then turns right again and walks 10 m. How far and in which direction is he from the start?", ["10 m West", "10 m East", "20 m West", "10 m North"], 0, "South 10, then right (West) 10, then right (North) 10. He is 10 m West of the start."),
    ],
    "seating-arrangements": [
        ("In a row of 40 students, Ravi is 15th from the left. What is his position from the right?", ["24th", "25th", "26th", "27th"], 2, "40 - 15 + 1 = 26."),
        ("Four friends A, B, C and D sit in a row. A is to the left of B, C is to the right of B, and D sits at the extreme right. Who sits second from the left?", ["A", "B", "C", "D"], 1, "The order is A, B, C, D. The second from the left is B."),
        ("Six people are numbered 1 to 6 and sit around a circular table in that order, equally spaced. Who sits opposite person 2?", ["3", "4", "5", "6"], 2, "Opposite means 3 seats away: 2 + 3 = 5."),
        ("P, Q, R, S and T sit in a row. P is at the left end. R is in the middle. T sits immediately to the right of R. S does not sit at either end. Who sits at the right end?", ["S", "T", "Q", "R"], 2, "Seats: P _ R T _. S cannot be at an end, so S takes seat 2 and Q takes seat 5."),
    ],
    "syllogisms": [
        ("Statements: All roses are flowers. All flowers are plants. Conclusion: All roses are plants.", ["Does not follow", "Follows", "Only some roses", "Cannot say"], 1, "Rose circle is inside flower circle, which is inside plant circle."),
        ("Statements: Some doctors are teachers. All teachers are kind. Conclusion: Some doctors are kind.", ["Definitely false", "Definitely true", "Cannot be determined", "None of these"], 1, "The doctors who are teachers are also kind."),
        ("Statements: All pens are tools. No tool is edible. Conclusion: No pen is edible.", ["Does not follow", "Only some pens", "Follows", "Cannot say"], 2, "Pens are inside tools; tools never overlap with edible things."),
        ("Statements: Some A are B. Some B are C. Conclusion: Some A are C.", ["Always true", "Not necessarily true", "Always false", "True only if A = C"], 1, "The A-B overlap and the B-C overlap may be different parts of B."),
    ],
    "analogies": [
        ("Pen : Write :: Knife : ?", ["Cook", "Cut", "Sharp", "Steel"], 1, "A pen is used to write; a knife is used to cut."),
        ("Hot : Cold :: Day : ?", ["Sun", "Light", "Night", "Morning"], 2, "Opposites: hot and cold, day and night."),
        ("Chapter : Book :: Room : ?", ["Wall", "House", "Door", "Floor"], 1, "A chapter is a part of a book; a room is a part of a house."),
        ("Plane : Pilot :: Ship : ?", ["Passenger", "Water", "Captain", "Port"], 2, "A pilot controls a plane; a captain controls a ship."),
    ],
    "puzzles": [
        ("A is older than B, B is older than C, and C is older than D. Who is the second youngest?", ["A", "B", "C", "D"], 2, "Order from oldest: A, B, C, D. The youngest is D, so the second youngest is C."),
        ("A father is 3 times as old as his son. The sum of their ages is 48. How old is the son?", ["10", "12", "14", "16"], 1, "Son = x, father = 3x. 4x = 48, so x = 12."),
        ("What is the angle between the hands of a clock at exactly 3 o'clock?", ["60 degrees", "75 degrees", "90 degrees", "120 degrees"], 2, "Each hour mark is 30 degrees. 3 x 30 = 90 degrees."),
        ("Today is Monday. What day will it be after 10 days?", ["Wednesday", "Thursday", "Friday", "Saturday"], 1, "10 = 7 + 3. Three days after Monday is Thursday."),
    ],
    "data-interpretation": [
        ("Monthly sales (units): Jan 40, Feb 60, Mar 80. What is the average monthly sales?", ["50", "60", "70", "80"], 1, "(40 + 60 + 80) / 3 = 60."),
        ("Monthly sales (units): Jan 40, Feb 60, Mar 80. What is the percentage increase from January to March?", ["50%", "75%", "100%", "200%"], 2, "(80 - 40) / 40 x 100 = 100%."),
        ("A pie chart of a student's day (360 degrees): Study 90, Sleep 120, Others 150. What percent of the day is spent studying?", ["20%", "25%", "30%", "35%"], 1, "90 / 360 x 100 = 25%."),
        ("Students in classes: A = 30, B = 45, C = 25. What percent of all students are in class B?", ["30%", "35%", "40%", "45%"], 3, "Total = 100. 45 / 100 x 100 = 45%."),
    ],
    # --------------------------------------------------------------- VERBAL
    "grammar": [
        ("Choose the correct word: Neither of the boys ___ present.", ["were", "was", "are", "have been"], 1, "'Neither' takes a singular verb: was."),
        ("Choose the correct word: She has been living here ___ 2015.", ["for", "since", "from", "at"], 1, "'Since' is used with a point in time."),
        ("Choose the correct word: He is ___ honest man.", ["a", "the", "an", "no article"], 2, "'Honest' starts with a vowel sound, so 'an'."),
        ("Choose the correct word: There is ___ water in the bottle than in the jug.", ["fewer", "many", "less", "little"], 2, "Water is uncountable, so 'less' is used."),
    ],
    "vocabulary": [
        ("What does 'meticulous' mean?", ["Careless", "Careful and precise", "Angry", "Lazy"], 1, "A meticulous person pays great attention to detail."),
        ("What does 'frugal' mean?", ["Wasteful", "Generous", "Economical", "Famous"], 2, "Frugal means careful about spending money."),
        ("What does 'candid' mean?", ["Secretive", "Honest and open", "Cruel", "Shy"], 1, "Candid means truthful and straightforward."),
        ("What does 'ephemeral' mean?", ["Eternal", "Lasting a very short time", "Huge", "Ancient"], 1, "Ephemeral things last only briefly."),
    ],
    "synonyms-antonyms": [
        ("Choose the synonym of 'abundant'.", ["Scarce", "Plentiful", "Weak", "Tiny"], 1, "Abundant and plentiful both mean existing in large amounts."),
        ("Choose the antonym of 'expand'.", ["Grow", "Increase", "Contract", "Stretch"], 2, "To expand is to get bigger; to contract is to get smaller."),
        ("Choose the synonym of 'brave'.", ["Timid", "Rude", "Courageous", "Silent"], 2, "Brave and courageous have the same meaning."),
        ("Choose the antonym of 'victory'.", ["Defeat", "Triumph", "Success", "Win"], 0, "The opposite of victory is defeat."),
    ],
    "sentence-correction": [
        ("Choose the correct sentence about knowing the answer.", ["She not know the answer.", "She doesn't know the answer.", "She don't knows the answer.", "She do not knows the answer."], 1, "'She' is singular, so 'doesn't' + base verb."),
        ("Choose the correct sentence comparing seniority.", ["He is senior to me.", "He is senior than me.", "He is more senior than me.", "He is seniorer than me."], 0, "'Senior' is followed by 'to', not 'than'."),
        ("Choose the correct sentence about meeting someone.", ["I am looking forward to meet you.", "I am looking forward to meeting you.", "I am looking forward meeting you.", "I am looking forward for meeting you."], 1, "'Look forward to' is followed by the -ing form."),
        ("Choose the correct sentence about information.", ["The informations is useful.", "The information are useful.", "The information is useful.", "The informations are usefull."], 2, "'Information' is uncountable and takes a singular verb."),
    ],
    "reading-comprehension": [
        ("Passage: Rivers have shaped human civilisation. Early cities grew near rivers because water was needed for farming, drinking and travel. Even today, many of the world's largest cities stand beside rivers.\n\nWhy did early cities grow near rivers?", ["Rivers were beautiful", "Water was needed for farming, drinking and travel", "Rivers were dangerous", "Ships had not been invented"], 1, "The passage states this directly in the second sentence."),
        ("Passage: Rivers have shaped human civilisation. Early cities grew near rivers because water was needed for farming, drinking and travel. Even today, many of the world's largest cities stand beside rivers.\n\nWhich statement is supported by the passage?", ["Rivers are no longer important", "Many large cities today stand beside rivers", "Early cities avoided water", "Rivers reduce farming"], 1, "The last sentence says this."),
        ("Passage: Regular exercise improves heart health, boosts mood and helps people sleep better. However, doing too much without rest can cause injury.\n\nWhat does the passage warn about?", ["Exercising at all", "Exercising too much without rest", "Sleeping too much", "Poor diet"], 1, "The final sentence warns about too much exercise without rest."),
        ("Passage: Regular exercise improves heart health, boosts mood and helps people sleep better. However, doing too much without rest can cause injury.\n\nWhat is the main idea?", ["Exercise is harmful", "Sleep is more important than exercise", "Exercise has benefits but needs balance", "Only the heart benefits from exercise"], 2, "The passage lists benefits and then adds a caution."),
    ],
    "fill-blanks": [
        ("Although it was raining, they ___ for a walk.", ["stay", "went", "goes", "going"], 1, "The sentence is in the past tense: went."),
        ("He is afraid ___ dogs.", ["from", "at", "of", "with"], 2, "'Afraid of' is the correct phrase."),
        ("The teacher asked the students to ___ silent.", ["remain", "remaining", "remains", "remained"], 0, "After 'to', use the base form: remain."),
        ("She was ___ tired to walk any further.", ["so", "too", "very", "much"], 1, "'Too ... to' shows that something is not possible."),
    ],
    "para-jumbles": [
        ("Arrange: (P) She opened the door. (Q) The bell rang. (R) A courier was standing outside.", ["PQR", "QPR", "RQP", "QRP"], 1, "The bell rings first (Q), she opens the door (P), then she sees the courier (R)."),
        ("Arrange: (P) At last the plant bloomed. (Q) Ria planted a seed. (R) She watered it every day.", ["PQR", "QRP", "RQP", "QPR"], 1, "Plant (Q), care for it (R), result (P)."),
        ("Arrange: (P) He boiled water. (Q) Sam wanted tea. (R) He added tea leaves.", ["PQR", "QRP", "QPR", "RPQ"], 2, "Wish (Q), boil water (P), add leaves (R)."),
        ("Arrange: (P) Finally, he reached the top. (Q) Dev began climbing the hill. (R) The path was steep and tiring.", ["QRP", "QPR", "RQP", "PQR"], 0, "Start (Q), difficulty (R), end (P). 'Finally' signals the last sentence."),
    ],
}
