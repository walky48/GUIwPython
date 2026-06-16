"""Seed the database with built-in recipes, holidays, and default tags.

Runs on first launch (when the recipes table is empty). Idempotent: safe to
call repeatedly.
"""
import db


BUILTIN_RECIPES = [
    ("Menemen", "Breakfast",
     "1. Heat olive oil in a pan.\n"
     "2. Add chopped peppers and cook until soft.\n"
     "3. Add chopped tomatoes and simmer for 5 min.\n"
     "4. Crack eggs into the pan and stir gently until set.\n"
     "5. Season with salt and serve with bread.",
     5,
     [("eggs", 4, ""), ("tomato", 3, ""), ("green pepper", 2, ""),
      ("olive oil", 2, "tbsp"), ("salt", None, "")],
     ["breakfast", "vegetarian", "traditional"]),
    ("Pancakes", "Breakfast",
     "1. Whisk flour, milk, egg, and sugar into a smooth batter.\n"
     "2. Heat a non-stick pan, ladle batter, flip once bubbles appear.\n"
     "3. Serve with syrup or jam.",
     4,
     [("flour", 200, "g"), ("milk", 250, "ml"), ("eggs", 2, ""),
      ("sugar", 2, "tbsp"), ("butter", 1, "tbsp")],
     ["breakfast", "kid-friendly", "dessert"]),
    ("Avocado Toast", "Breakfast",
     "1. Toast the bread.\n"
     "2. Mash avocado with lemon juice, salt, pepper.\n"
     "3. Spread on toast, top with chili flakes.",
     4,
     [("bread", 2, "slice"), ("avocado", 1, ""), ("lemon juice", 1, "tsp"),
      ("salt", None, ""), ("chili flakes", None, "")],
     ["breakfast", "vegan", "quick"]),

    ("Lentil Soup (Mercimek Çorbası)", "Soup",
     "1. Saute onion and carrot in olive oil.\n"
     "2. Add lentils, water, and tomato paste; simmer 25 min.\n"
     "3. Blend smooth, season with cumin and lemon.\n"
     "4. Serve hot with bread.",
     5,
     [("red lentils", 200, "g"), ("onion", 1, ""), ("carrot", 1, ""),
      ("tomato paste", 1, "tbsp"), ("cumin", 1, "tsp"), ("water", 1.5, "L"),
      ("lemon", 0.5, "")],
     ["soup", "vegan", "traditional"]),
    ("Tomato Soup", "Soup",
     "1. Saute onion and garlic.\n"
     "2. Add canned tomatoes, broth, and basil.\n"
     "3. Simmer 20 min then blend.\n"
     "4. Stir in cream and serve.",
     4,
     [("canned tomatoes", 800, "g"), ("onion", 1, ""), ("garlic", 2, "clove"),
      ("vegetable broth", 500, "ml"), ("cream", 100, "ml"),
      ("basil", None, "")],
     ["soup", "vegetarian", "festive"]),

    ("Caesar Salad", "Salad",
     "1. Whisk mayo, anchovy paste, lemon, garlic, parmesan.\n"
     "2. Toss romaine with dressing.\n"
     "3. Top with croutons and extra parmesan.",
     4,
     [("romaine lettuce", 1, "head"), ("parmesan", 50, "g"),
      ("croutons", 1, "cup"), ("mayonnaise", 3, "tbsp"),
      ("anchovy paste", 1, "tsp"), ("lemon juice", 1, "tbsp"),
      ("garlic", 1, "clove")],
     ["salad", "quick"]),
    ("Cucumber Yogurt (Cacık)", "Salad",
     "1. Grate cucumber and squeeze out water.\n"
     "2. Mix with yogurt, garlic, dill, mint.\n"
     "3. Salt to taste; chill before serving.",
     5,
     [("cucumber", 2, ""), ("yogurt", 500, "g"), ("garlic", 1, "clove"),
      ("dill", None, ""), ("dried mint", None, ""), ("salt", None, "")],
     ["salad", "vegetarian", "traditional"]),

    ("Spaghetti Carbonara", "Dinner",
     "1. Boil spaghetti in salted water.\n"
     "2. Fry pancetta until crisp.\n"
     "3. Whisk yolks with parmesan and pepper.\n"
     "4. Toss hot pasta with pancetta off heat, then with the yolk mix.\n"
     "5. Serve immediately.",
     5,
     [("spaghetti", 200, "g"), ("pancetta", 100, "g"),
      ("egg yolks", 2, ""), ("parmesan", 50, "g"),
      ("black pepper", None, "")],
     ["pasta", "quick"]),
    ("Roasted Lamb", "Dinner",
     "1. Rub lamb leg with garlic, rosemary, olive oil, salt, pepper.\n"
     "2. Roast at 180°C for ~1.5 h, basting twice.\n"
     "3. Rest 15 min before slicing.",
     5,
     [("lamb leg", 2, "kg"), ("garlic", 4, "clove"),
      ("rosemary", 2, "sprig"), ("olive oil", 3, "tbsp"),
      ("salt", None, ""), ("pepper", None, "")],
     ["festive", "traditional", "bayram"]),
    ("Chicken Curry", "Dinner",
     "1. Saute onion, ginger, garlic.\n"
     "2. Add chicken, brown the pieces.\n"
     "3. Add curry powder, tomato, coconut milk.\n"
     "4. Simmer 25 min. Serve with rice.",
     4,
     [("chicken thigh", 600, "g"), ("onion", 1, ""), ("ginger", 1, "tbsp"),
      ("garlic", 2, "clove"), ("curry powder", 2, "tbsp"),
      ("tomato", 2, ""), ("coconut milk", 400, "ml")],
     ["spicy"]),
    ("Vegetable Stir Fry", "Dinner",
     "1. Heat oil in a wok over high heat.\n"
     "2. Add hard veg (carrot, broccoli) first; then peppers and snap peas.\n"
     "3. Add soy sauce, garlic, ginger, sesame oil.\n"
     "4. Toss 2 minutes; serve over rice.",
     4,
     [("broccoli", 200, "g"), ("carrot", 1, ""), ("bell pepper", 1, ""),
      ("snap peas", 100, "g"), ("soy sauce", 2, "tbsp"),
      ("ginger", 1, "tsp"), ("garlic", 2, "clove"),
      ("sesame oil", 1, "tsp")],
     ["vegan", "quick"]),

    ("Apple Pie", "Dessert",
     "1. Toss sliced apples with sugar, cinnamon, lemon.\n"
     "2. Line a pie dish with pastry; fill with apples; top with pastry lattice.\n"
     "3. Bake 45 min at 180°C until golden.",
     5,
     [("apples", 6, ""), ("sugar", 100, "g"), ("cinnamon", 1, "tsp"),
      ("lemon juice", 1, "tbsp"), ("shortcrust pastry", 500, "g")],
     ["dessert", "festive", "kid-friendly"]),
    ("Baklava", "Dessert",
     "1. Layer phyllo with melted butter and chopped walnuts.\n"
     "2. Cut into diamonds; bake 40 min at 170°C.\n"
     "3. Pour cooled lemon-honey syrup over hot baklava; rest overnight.",
     5,
     [("phyllo pastry", 500, "g"), ("walnuts", 300, "g"),
      ("butter", 250, "g"), ("sugar", 300, "g"), ("honey", 100, "g"),
      ("lemon", 1, "")],
     ["dessert", "traditional", "bayram", "festive"]),

    ("Mulled Wine", "Drink",
     "1. Combine wine, orange slices, cloves, cinnamon, star anise, sugar.\n"
     "2. Heat gently 20 min — do not boil.\n"
     "3. Strain and serve warm.",
     4,
     [("red wine", 750, "ml"), ("orange", 1, ""), ("cloves", 6, ""),
      ("cinnamon stick", 2, ""), ("star anise", 2, ""), ("sugar", 50, "g")],
     ["festive"]),
    ("Lemonade", "Drink",
     "1. Squeeze lemons.\n"
     "2. Stir lemon juice with sugar and cold water.\n"
     "3. Add ice and mint.",
     4,
     [("lemon", 4, ""), ("sugar", 100, "g"), ("water", 1, "L"),
      ("mint", None, ""), ("ice", None, "")],
     ["quick", "kid-friendly"]),

    ("Hummus", "Snack",
     "1. Blend chickpeas, tahini, lemon, garlic, olive oil, cumin.\n"
     "2. Add cold water gradually for smoothness.\n"
     "3. Serve with olive oil on top.",
     5,
     [("chickpeas", 400, "g"), ("tahini", 3, "tbsp"),
      ("lemon juice", 2, "tbsp"), ("garlic", 1, "clove"),
      ("olive oil", 2, "tbsp"), ("cumin", 1, "tsp")],
     ["vegan", "quick"]),
    ("Falafel", "Snack",
     "1. Soak dried chickpeas overnight (do not cook).\n"
     "2. Blend chickpeas with onion, garlic, parsley, cumin, coriander, flour.\n"
     "3. Form into balls; deep-fry in hot oil until golden.\n"
     "4. Serve with tahini sauce and pita bread.",
     5,
     [("dried chickpeas", 300, "g"), ("onion", 1, ""),
      ("garlic", 3, "clove"), ("parsley", None, ""),
      ("cumin", 1, "tsp"), ("coriander", 1, "tsp"),
      ("flour", 2, "tbsp"), ("vegetable oil", None, "")],
     ["vegan", "traditional"]),

    ("Omelette", "Breakfast",
     "1. Whisk eggs with salt and pepper.\n"
     "2. Melt butter in a non-stick pan over medium heat.\n"
     "3. Pour eggs in; tilt the pan to spread.\n"
     "4. When mostly set, fold in half and slide onto a plate.",
     4,
     [("eggs", 3, ""), ("butter", 1, "tbsp"),
      ("salt", None, ""), ("black pepper", None, ""),
      ("chives", None, "")],
     ["breakfast", "quick", "vegetarian"]),
    ("Granola", "Breakfast",
     "1. Heat oven to 150°C.\n"
     "2. Mix oats, nuts, honey and oil in a bowl.\n"
     "3. Spread on a baking sheet; bake 30 min, stirring twice.\n"
     "4. Cool completely; stir in dried fruit. Store in a jar.",
     4,
     [("rolled oats", 300, "g"), ("almonds", 100, "g"),
      ("walnuts", 50, "g"), ("honey", 100, "g"),
      ("vegetable oil", 60, "ml"),
      ("raisins", 100, "g"), ("dried cranberries", 50, "g")],
     ["breakfast", "vegetarian"]),

    ("Chicken Noodle Soup", "Soup",
     "1. Simmer chicken thighs in broth with onion, carrot, celery for 25 min.\n"
     "2. Remove chicken, shred, and return to the pot.\n"
     "3. Add noodles; cook 8 min.\n"
     "4. Season with salt, pepper and fresh parsley.",
     5,
     [("chicken thigh", 500, "g"), ("chicken broth", 1.5, "L"),
      ("onion", 1, ""), ("carrot", 2, ""), ("celery", 2, "stalk"),
      ("egg noodles", 200, "g"), ("parsley", None, ""),
      ("salt", None, ""), ("black pepper", None, "")],
     ["soup", "traditional"]),

    ("Greek Salad", "Salad",
     "1. Chop cucumber, tomato, red onion, and bell pepper.\n"
     "2. Combine with olives and crumbled feta in a bowl.\n"
     "3. Drizzle with olive oil; sprinkle oregano, salt, pepper.\n"
     "4. Toss gently and serve.",
     5,
     [("cucumber", 1, ""), ("tomato", 4, ""), ("red onion", 0.5, ""),
      ("green bell pepper", 1, ""), ("kalamata olives", 100, "g"),
      ("feta cheese", 200, "g"), ("olive oil", 3, "tbsp"),
      ("oregano", 1, "tsp"),
      ("salt", None, ""), ("black pepper", None, "")],
     ["salad", "vegetarian", "traditional"]),

    ("Beef Stroganoff", "Dinner",
     "1. Slice beef into thin strips; brown in butter, set aside.\n"
     "2. Sauté onion and mushrooms until soft.\n"
     "3. Stir in flour, then beef broth and Dijon; simmer 5 min.\n"
     "4. Add sour cream and beef back in. Heat through. Serve over noodles.",
     5,
     [("beef sirloin", 500, "g"), ("button mushrooms", 300, "g"),
      ("onion", 1, ""), ("butter", 50, "g"),
      ("flour", 2, "tbsp"), ("beef broth", 400, "ml"),
      ("dijon mustard", 1, "tbsp"), ("sour cream", 200, "ml"),
      ("egg noodles", 300, "g")],
     ["traditional", "festive"]),
    ("Salmon Teriyaki", "Dinner",
     "1. Mix soy sauce, mirin, sugar, ginger; simmer to a glossy glaze.\n"
     "2. Pan-fry salmon skin-down for 4 min, flip and cook 3 min.\n"
     "3. Pour glaze over; cook 1 min, basting.\n"
     "4. Serve with steamed rice and a sprinkle of sesame seeds.",
     5,
     [("salmon fillet", 400, "g"), ("soy sauce", 4, "tbsp"),
      ("mirin", 3, "tbsp"), ("sugar", 1, "tbsp"),
      ("ginger", 1, "tsp"), ("sesame seeds", 1, "tsp"),
      ("rice", 200, "g")],
     ["quick"]),
    ("Margherita Pizza", "Dinner",
     "1. Stretch pizza dough on a floured board.\n"
     "2. Spread tomato sauce; tear fresh mozzarella over.\n"
     "3. Bake at the oven's max temperature on a hot stone or tray, 8–10 min.\n"
     "4. Top with fresh basil; drizzle olive oil; pinch of salt.",
     5,
     [("pizza dough", 250, "g"), ("tomato sauce", 100, "g"),
      ("fresh mozzarella", 200, "g"), ("basil", None, ""),
      ("olive oil", 1, "tbsp"), ("salt", None, "")],
     ["pasta", "vegetarian", "kid-friendly"]),

    ("Tiramisu", "Dessert",
     "1. Whisk yolks with sugar; beat in mascarpone.\n"
     "2. Fold in whipped cream until smooth.\n"
     "3. Dip ladyfingers briefly in cooled espresso; layer in a dish.\n"
     "4. Spread mascarpone mix over; repeat. Dust cocoa, chill 4 h.",
     5,
     [("egg yolks", 4, ""), ("sugar", 100, "g"),
      ("mascarpone", 500, "g"), ("heavy cream", 250, "ml"),
      ("ladyfingers", 24, ""), ("strong espresso", 300, "ml"),
      ("cocoa powder", 2, "tbsp")],
     ["dessert", "festive"]),
    ("Brownies", "Dessert",
     "1. Melt butter and chocolate together over low heat.\n"
     "2. Whisk in sugar, then eggs and vanilla.\n"
     "3. Fold in flour and salt; pour into a lined tin.\n"
     "4. Bake at 175°C for 25 min; cool before slicing.",
     5,
     [("butter", 200, "g"), ("dark chocolate", 200, "g"),
      ("sugar", 250, "g"), ("eggs", 3, ""),
      ("vanilla extract", 1, "tsp"),
      ("flour", 100, "g"), ("salt", None, "")],
     ["dessert", "kid-friendly"]),
]


def _seed_recipes(conn):
    for title, category, instructions, rating, ingredients, tags in BUILTIN_RECIPES:
        recipe_id = db.insert_builtin_recipe(conn, title, category, instructions, rating)
        for i, (name, qty, unit) in enumerate(ingredients):
            db.insert_ingredient(conn, recipe_id, name, qty, unit, i)
        for tag_name in tags:
            tag_id = db.insert_or_get_tag(conn, tag_name)
            db.link_recipe_tag(conn, recipe_id, tag_id)


import calendar


EID_AL_FITR_DATES = {
    2026: "2026-03-20",
    2027: "2027-03-09",
    2028: "2028-02-26",
    2029: "2029-02-14",
    2030: "2030-02-04",
}
EID_AL_ADHA_DATES = {
    2026: "2026-05-27",
    2027: "2027-05-17",
    2028: "2028-05-05",
    2029: "2029-04-24",
    2030: "2030-04-13",
}
EASTER_DATES = {
    2026: "2026-04-05",
    2027: "2027-03-28",
    2028: "2028-04-16",
    2029: "2029-04-01",
    2030: "2030-04-21",
}


def _thanksgiving_date(year):
    """US Thanksgiving = 4th Thursday of November."""
    cal = calendar.monthcalendar(year, 11)
    thursdays = [week[calendar.THURSDAY] for week in cal if week[calendar.THURSDAY] != 0]
    return f"{year}-11-{thursdays[3]:02d}"


FIXED_HOLIDAYS = [
    ("New Year", "festive", "01-01"),
    ("Valentine's Day", "dessert", "02-14"),
    ("Children's Day", "kid-friendly", "04-23"),
    ("Republic Day", "traditional", "10-29"),
    ("Halloween", "spooky", "10-31"),
    ("Christmas", "festive", "12-25"),
]


def _seed_holidays(conn):
    for year in range(2026, 2031):
        for name, tag, mmdd in FIXED_HOLIDAYS:
            db.insert_holiday(conn, name, f"{year}-{mmdd}", tag)
        db.insert_holiday(conn, "Easter", EASTER_DATES[year], "festive")
        db.insert_holiday(conn, "Eid al-Fitr", EID_AL_FITR_DATES[year], "bayram")
        db.insert_holiday(conn, "Eid al-Adha", EID_AL_ADHA_DATES[year], "bayram")
        db.insert_holiday(conn, "Thanksgiving", _thanksgiving_date(year), "festive")


DEFAULT_TAG_NAMES = [
    "vegetarian", "vegan", "quick", "kid-friendly", "spicy", "dessert",
    "bayram", "festive", "traditional", "spooky", "holiday", "pasta",
    "soup", "salad", "breakfast",
]


def _seed_default_tags(conn):
    for name in DEFAULT_TAG_NAMES:
        db.insert_or_get_tag(conn, name)


def seed_if_empty(conn):
    """Populate the database if it has no recipes yet. Idempotent."""
    if db.recipe_count(conn) > 0:
        return
    _seed_default_tags(conn)
    _seed_recipes(conn)
    if db.holiday_count(conn) == 0:
        _seed_holidays(conn)
    conn.commit()
