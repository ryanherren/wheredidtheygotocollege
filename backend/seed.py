"""
Seed the database with sample athlete data.
Run: python -m backend.seed
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from backend.database import init_db, get_db

SEED_DATA = [
    # NBA
    ("LeBron James", "Basketball", "NBA", [("St. Vincent-St. Mary HS (No College)", None, None)]),
    ("Stephen Curry", "Basketball", "NBA", [("Davidson", 2006, 2009)]),
    ("Kevin Durant", "Basketball", "NBA", [("Texas", 2006, 2007)]),
    ("Kawhi Leonard", "Basketball", "NBA", [("San Diego State", 2009, 2011)]),
    ("Giannis Antetokounmpo", "Basketball", "NBA", [("No College", None, None)]),
    ("Jayson Tatum", "Basketball", "NBA", [("Duke", 2016, 2017)]),
    ("Luka Doncic", "Basketball", "NBA", [("No College", None, None)]),
    ("Jimmy Butler", "Basketball", "NBA", [("Tyler JC", 2007, 2008), ("Marquette", 2008, 2011)]),
    ("Anthony Edwards", "Basketball", "NBA", [("Georgia", 2019, 2020)]),
    ("Damian Lillard", "Basketball", "NBA", [("Weber State", 2008, 2012)]),
    ("Zion Williamson", "Basketball", "NBA", [("Duke", 2018, 2019)]),
    ("Ja Morant", "Basketball", "NBA", [("Murray State", 2017, 2019)]),
    ("Devin Booker", "Basketball", "NBA", [("Kentucky", 2014, 2015)]),
    ("Trae Young", "Basketball", "NBA", [("Oklahoma", 2017, 2018)]),
    ("Donovan Mitchell", "Basketball", "NBA", [("Louisville", 2015, 2017)]),
    ("Bam Adebayo", "Basketball", "NBA", [("Kentucky", 2016, 2017)]),
    ("Domantas Sabonis", "Basketball", "NBA", [("Gonzaga", 2014, 2016)]),
    ("De'Aaron Fox", "Basketball", "NBA", [("Kentucky", 2016, 2017)]),
    ("Tyrese Haliburton", "Basketball", "NBA", [("Iowa State", 2018, 2020)]),
    ("Paolo Banchero", "Basketball", "NBA", [("Duke", 2021, 2022)]),
    ("Chet Holmgren", "Basketball", "NBA", [("Gonzaga", 2021, 2022)]),
    ("Victor Wembanyama", "Basketball", "NBA", [("No College", None, None)]),
    ("Russell Westbrook", "Basketball", "NBA", [("UCLA", 2006, 2008)]),
    ("Chris Paul", "Basketball", "NBA", [("Wake Forest", 2003, 2005)]),
    ("Paul George", "Basketball", "NBA", [("Fresno State", 2008, 2010)]),
    ("Kyrie Irving", "Basketball", "NBA", [("Duke", 2010, 2011)]),
    ("James Harden", "Basketball", "NBA", [("Arizona State", 2007, 2009)]),
    ("Joel Embiid", "Basketball", "NBA", [("Kansas", 2013, 2014)]),
    ("Nikola Jokic", "Basketball", "NBA", [("No College", None, None)]),
    ("Anthony Davis", "Basketball", "NBA", [("Kentucky", 2011, 2012)]),
    ("Kemba Walker", "Basketball", "NBA", [("UConn", 2008, 2011)]),
    ("CJ McCollum", "Basketball", "NBA", [("Lehigh", 2009, 2013)]),
    ("Bradley Beal", "Basketball", "NBA", [("Florida", 2011, 2012)]),
    ("Jalen Brunson", "Basketball", "NBA", [("Villanova", 2016, 2018)]),
    ("Derrick White", "Basketball", "NBA", [("Colorado-Colorado Springs", 2012, 2015), ("Colorado", 2015, 2017)]),
    ("Marcus Smart", "Basketball", "NBA", [("Oklahoma State", 2012, 2014)]),
    ("Draymond Green", "Basketball", "NBA", [("Michigan State", 2008, 2012)]),
    ("Klay Thompson", "Basketball", "NBA", [("Washington State", 2008, 2011)]),
    ("Jrue Holiday", "Basketball", "NBA", [("UCLA", 2008, 2009)]),
    ("Khris Middleton", "Basketball", "NBA", [("Texas A&M", 2009, 2012)]),

    # NFL
    ("Patrick Mahomes", "Football", "NFL", [("Texas Tech", 2014, 2017)]),
    ("Josh Allen", "Football", "NFL", [("Reedley College", 2015, 2016), ("Wyoming", 2016, 2018)]),
    ("Joe Burrow", "Football", "NFL", [("Ohio State", 2015, 2018), ("LSU", 2018, 2020)]),
    ("Lamar Jackson", "Football", "NFL", [("Louisville", 2015, 2018)]),
    ("Jalen Hurts", "Football", "NFL", [("Alabama", 2016, 2019), ("Oklahoma", 2019, 2020)]),
    ("Justin Herbert", "Football", "NFL", [("Oregon", 2016, 2020)]),
    ("Trevor Lawrence", "Football", "NFL", [("Clemson", 2018, 2021)]),
    ("Tua Tagovailoa", "Football", "NFL", [("Alabama", 2017, 2020)]),
    ("Dak Prescott", "Football", "NFL", [("Mississippi State", 2012, 2016)]),
    ("Travis Kelce", "Football", "NFL", [("Cincinnati", 2008, 2013)]),
    ("Tyreek Hill", "Football", "NFL", [("Garden City CC", 2013, 2014), ("West Alabama", 2014, 2016)]),
    ("Davante Adams", "Football", "NFL", [("Fresno State", 2012, 2014)]),
    ("Derrick Henry", "Football", "NFL", [("Alabama", 2013, 2016)]),
    ("Nick Bosa", "Football", "NFL", [("Ohio State", 2016, 2019)]),
    ("Aaron Donald", "Football", "NFL", [("Pittsburgh", 2010, 2014)]),
    ("T.J. Watt", "Football", "NFL", [("Wisconsin", 2013, 2017)]),
    ("Micah Parsons", "Football", "NFL", [("Penn State", 2018, 2020)]),
    ("Sauce Gardner", "Football", "NFL", [("Cincinnati", 2019, 2022)]),
    ("Justin Jefferson", "Football", "NFL", [("LSU", 2017, 2020)]),
    ("Ja'Marr Chase", "Football", "NFL", [("LSU", 2018, 2021)]),
    ("CeeDee Lamb", "Football", "NFL", [("Oklahoma", 2017, 2020)]),
    ("A.J. Brown", "Football", "NFL", [("Ole Miss", 2016, 2019)]),
    ("Stefon Diggs", "Football", "NFL", [("Maryland", 2012, 2015)]),
    ("Christian McCaffrey", "Football", "NFL", [("Stanford", 2014, 2017)]),
    ("Saquon Barkley", "Football", "NFL", [("Penn State", 2015, 2018)]),
    ("Jonathan Taylor", "Football", "NFL", [("Wisconsin", 2017, 2020)]),
    ("Myles Garrett", "Football", "NFL", [("Texas A&M", 2014, 2017)]),
    ("Maxx Crosby", "Football", "NFL", [("Eastern Michigan", 2015, 2019)]),
    ("Fred Warner", "Football", "NFL", [("BYU", 2014, 2018)]),
    ("Roquan Smith", "Football", "NFL", [("Georgia", 2015, 2018)]),

    # MLB
    ("Shohei Ohtani", "Baseball", "MLB", [("No College", None, None)]),
    ("Mike Trout", "Baseball", "MLB", [("No College (Drafted out of HS)", None, None)]),
    ("Aaron Judge", "Baseball", "MLB", [("Fresno State", 2011, 2013)]),
    ("Mookie Betts", "Baseball", "MLB", [("No College (Drafted out of HS)", None, None)]),
    ("Ronald Acuna Jr.", "Baseball", "MLB", [("No College", None, None)]),
    ("Bryce Harper", "Baseball", "MLB", [("College of Southern Nevada", 2010, 2010)]),
    ("Juan Soto", "Baseball", "MLB", [("No College", None, None)]),
    ("Trea Turner", "Baseball", "MLB", [("NC State", 2011, 2014)]),
    ("Freddie Freeman", "Baseball", "MLB", [("No College (Drafted out of HS)", None, None)]),
    ("Corey Seager", "Baseball", "MLB", [("No College (Drafted out of HS)", None, None)]),
    ("Gerrit Cole", "Baseball", "MLB", [("UCLA", 2009, 2011)]),
    ("Max Scherzer", "Baseball", "MLB", [("Missouri", 2003, 2006)]),
    ("Jacob deGrom", "Baseball", "MLB", [("Stetson", 2008, 2010)]),
    ("Corbin Burnes", "Baseball", "MLB", [("St. Mary's", 2014, 2016)]),
    ("Spencer Strider", "Baseball", "MLB", [("Clemson", 2019, 2020)]),
    ("Pete Alonso", "Baseball", "MLB", [("Florida", 2014, 2016)]),
    ("Vladimir Guerrero Jr.", "Baseball", "MLB", [("No College", None, None)]),
    ("Bo Bichette", "Baseball", "MLB", [("No College (Drafted out of HS)", None, None)]),
    ("Julio Rodriguez", "Baseball", "MLB", [("No College", None, None)]),
    ("Marcus Semien", "Baseball", "MLB", [("California", 2009, 2011)]),

    # NHL
    ("Connor McDavid", "Hockey", "NHL", [("No College (OHL)", None, None)]),
    ("Nathan MacKinnon", "Hockey", "NHL", [("No College (QMJHL)", None, None)]),
    ("Auston Matthews", "Hockey", "NHL", [("No College", None, None)]),
    ("Cale Makar", "Hockey", "NHL", [("UMass", 2017, 2019)]),
    ("Jack Hughes", "Hockey", "NHL", [("No College (USNTDP)", None, None)]),
    ("Jack Eichel", "Hockey", "NHL", [("Boston University", 2014, 2015)]),
    ("Matthew Tkachuk", "Hockey", "NHL", [("No College (OHL)", None, None)]),
    ("Mika Zibanejad", "Hockey", "NHL", [("No College", None, None)]),
    ("Adam Fox", "Hockey", "NHL", [("Harvard", 2016, 2019)]),
    ("Zach Werenski", "Hockey", "NHL", [("Michigan", 2014, 2016)]),
    ("Quinn Hughes", "Hockey", "NHL", [("Michigan", 2017, 2019)]),
    ("Charlie McAvoy", "Hockey", "NHL", [("Boston University", 2016, 2017)]),
    ("Jason Robertson", "Hockey", "NHL", [("No College (OHL)", None, None)]),
    ("Kirill Kaprizov", "Hockey", "NHL", [("No College", None, None)]),
    ("Tage Thompson", "Hockey", "NHL", [("UConn", 2015, 2017)]),

    # MLS
    ("Christian Pulisic", "Soccer", "MLS/USMNT", [("No College", None, None)]),
    ("Weston McKennie", "Soccer", "MLS/USMNT", [("No College", None, None)]),
    ("Tyler Adams", "Soccer", "MLS/USMNT", [("No College", None, None)]),
    ("Jordan Morris", "Soccer", "MLS", [("Stanford", 2013, 2015)]),
    ("Daryl Dike", "Soccer", "MLS", [("Virginia", 2018, 2020)]),

    # WNBA
    ("A'ja Wilson", "Basketball", "WNBA", [("South Carolina", 2014, 2018)]),
    ("Breanna Stewart", "Basketball", "WNBA", [("UConn", 2012, 2016)]),
    ("Caitlin Clark", "Basketball", "WNBA", [("Iowa", 2020, 2024)]),
    ("Angel Reese", "Basketball", "WNBA", [("Maryland", 2020, 2022), ("LSU", 2022, 2024)]),
    ("Paige Bueckers", "Basketball", "WNBA", [("UConn", 2020, 2025)]),
    ("Sabrina Ionescu", "Basketball", "WNBA", [("Oregon", 2016, 2020)]),
    ("Kelsey Plum", "Basketball", "WNBA", [("Washington", 2013, 2017)]),
    ("Alyssa Thomas", "Basketball", "WNBA", [("Maryland", 2010, 2014)]),
    ("Napheesa Collier", "Basketball", "WNBA", [("UConn", 2015, 2019)]),
    ("Kahleah Copper", "Basketball", "WNBA", [("Rutgers", 2013, 2016)]),
]


async def seed():
    await init_db()
    db = await get_db()
    try:
        cursor = await db.execute("SELECT COUNT(*) FROM players")
        count = (await cursor.fetchone())[0]
        if count > 0:
            print(f"Database already has {count} players. Skipping seed.")
            return

        for name, sport, league, colleges in SEED_DATA:
            cursor = await db.execute(
                "INSERT INTO players (name, sport, league) VALUES (?, ?, ?)",
                [name, sport, league],
            )
            player_id = cursor.lastrowid

            for college, ys, ye in colleges:
                await db.execute(
                    "INSERT INTO player_colleges (player_id, college, year_start, year_end) VALUES (?, ?, ?, ?)",
                    [player_id, college, ys, ye],
                )

            await db.execute(
                "INSERT INTO players_fts(rowid, name) VALUES (?, ?)",
                [player_id, name],
            )

        await db.commit()
        print(f"Seeded {len(SEED_DATA)} players.")
    finally:
        await db.close()


if __name__ == "__main__":
    asyncio.run(seed())
