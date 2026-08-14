import pandas as pd

PROFILE_PATH = "datasets/bowler_profiles.csv"


# ============================================================
# VERIFIED / PRIMARY BOWLING STYLE
# ============================================================
#
# pace = pace / fast / medium-fast / medium bowling
# spin = off-spin / leg-spin / left-arm orthodox / wrist-spin
#
# We classify the player's bowling style, not batting role.
# ============================================================

BOWLER_STYLES = {

    # -------------------------
    # SPIN
    # -------------------------

    "R Ashwin": "spin",
    "SP Narine": "spin",
    "RA Jadeja": "spin",
    "YS Chahal": "spin",
    "PP Chawla": "spin",
    "AR Patel": "spin",
    "Rashid Khan": "spin",
    "Harbhajan Singh": "spin",
    "A Mishra": "spin",
    "Kuldeep Yadav": "spin",
    "Ravi Bishnoi": "spin",
    "RD Chahar": "spin",
    "KV Sharma": "spin",
    "M Muralitharan": "spin",
    "Shakib Al Hasan": "spin",
    "S Nadeem": "spin",
    "Imran Tahir": "spin",
    "SK Warne": "spin",
    "Washington Sundar": "spin",
    "YK Pathan": "spin",
    "M Kartik": "spin",
    "Noor Ahmad": "spin",
    "SB Jakati": "spin",
    "S Gopal": "spin",
    "A Kumble": "spin",
    "Iqbal Abdulla": "spin",
    "SK Raina": "spin",
    "GJ Maxwell": "spin",

    # -------------------------
    # PACE
    # -------------------------

    "B Kumar": "pace",
    "JJ Bumrah": "pace",
    "DJ Bravo": "pace",
    "Sandeep Sharma": "pace",
    "UT Yadav": "pace",
    "Mohammed Shami": "pace",
    "SL Malinga": "pace",
    "TA Boult": "pace",
    "Mohammed Siraj": "pace",
    "HV Patel": "pace",
    "P Kumar": "pace",
    "I Sharma": "pace",
    "MM Sharma": "pace",
    "JD Unadkat": "pace",
    "K Rabada": "pace",
    "SN Thakur": "pace",
    "DW Steyn": "pace",
    "Z Khan": "pace",
    "CV Varun": "spin",
    "R Vinay Kumar": "pace",
    "DL Chahar": "pace",
    "Arshdeep Singh": "pace",
    "SR Watson": "pace",
    "IK Pathan": "pace",
    "A Nehra": "pace",
    "AD Russell": "pace",
    "PJ Cummins": "pace",
    "DS Kulkarni": "pace",
    "RP Singh": "pace",
    "HH Pandya": "pace",
    "Avesh Khan": "pace",
    "M Prasidh Krishna": "pace",
    "JA Morkel": "pace",
    "CH Morris": "pace",
    "JH Kallis": "pace",
    "KK Ahmed": "pace",
    "M Morkel": "pace",
    "R Bhatia": "pace",
    "JC Archer": "pace",
    "T Natarajan": "pace",
    "AB Dinda": "pace",
    "KA Pollard": "pace",
    "L Balaji": "pace",
    "SK Trivedi": "pace",
    "MM Patel": "pace",
    "MJ McClenaghan": "pace",
    "SM Curran": "pace",
    "MG Johnson": "pace",
    "JP Faulkner": "pace",
    "JO Holder": "pace",
    "MA Starc": "pace",
    "TG Southee": "pace",
    "S Kaul": "pace",
    "JR Hazlewood": "pace",
    "TU Deshpande": "pace",
    "A Nortje": "pace",
    "LH Ferguson": "pace",
    "M Jansen": "pace",
    "VR Aaron": "pace",
    "VG Arora": "pace",
    "MS Gony": "pace",
    "DT Christian": "pace",
    "Yash Dayal": "pace",
    "B Lee": "pace",
    "PJ Sangwan": "pace",
    "MC Henriques": "pace",
    "MP Stoinis": "pace",
    "S Sreesanth": "pace",
    "R Sharma": "spin",
        # ========================================================
    # RECENT IPL BOWLERS — ALL TEAMS
    # ========================================================

    # -------------------------
    # PACE
    # -------------------------

    "Mukesh Kumar": "pace",
    "DS Rathi": "spin",
    "Harshit Rana": "pace",
    "E Malinga": "pace",
    "Prince Yadav": "pace",
    "A Kamboj": "pace",
    "M Pathirana": "pace",
    "Mohsin Khan": "pace",
    "N Burger": "pace",
    "Nithish Kumar Reddy": "pace",
    "Kartik Tyagi": "pace",
    "Rasikh Salam": "pace",
    "Vijaykumar Vyshak": "pace",
    "L Ngidi": "pace",
    "R Shepherd": "pace",
    "Arshad Khan": "pace",
    "AS Roy": "pace",
    "Shivang Kumar": "pace",
    "Azmatullah Omarzai": "pace",
    "Naveen-ul-Haq": "pace",
    "MP Yadav": "pace",
    "Yash Thakur": "pace",
    "Mustafizur Rahman": "pace",
    "C Green": "pace",
    "Mukesh Choudhary": "pace",
    "J Overton": "pace",
    "G Coetzee": "pace",
    "Zeeshan Ansari": "spin",
    "Harsh Dubey": "spin",
    "Ashwani Kumar": "pace",
    "Yash Raj Punja": "pace",
    "N Thushara": "pace",
    "C Bosch": "pace",
    "PP Hinge": "pace",
    "Gurjapneet Singh": "pace",
    "JA Duffy": "pace",
    "AJ Hosein": "pace",
    "Akash Deep": "pace",
    "PVD Chameera": "pace",
    "Akash Madhwal": "pace",
    "Akash Singh": "pace",
    "Fazalhaq Farooqi": "pace",
    "SH Johnson": "pace",
    "KA Jamieson": "pace",
    "W O'Rourke": "pace",
    "AS Joseph": "pace",
    "Abhinandan Singh": "pace",
    "RJ Gleeson": "pace",
    "B Muzarabani": "pace",
    "LB Williams": "pace",
    "KT Maphaka": "pace",
    "L Wood": "pace",
    "DA Payne": "pace",
    "S Joseph": "pace",
    "S Sandeep Warrier": "pace",
    "JA Richardson": "pace",
    "NT Ellis": "pace",
    "J Little": "pace",
    "BJ Dwarshuis": "pace",
    "V Kaverappa": "pace",
    "AF Milne": "pace",
    "C Sakariya": "pace",
    "Navdeep Saini": "pace",
    "Sumit Kumar": "pace",
    "Yudhvir Singh": "pace",

    # -------------------------
    # SPIN
    # -------------------------

    "KH Pandya": "spin",
    "Suyash Sharma": "spin",
    "Harpreet Brar": "spin",
    "R Sai Kishore": "spin",
    "MJ Santner": "spin",
    "M Theekshana": "spin",
    "PWH de Silva": "spin",
    "AM Ghazanfar": "spin",
    "Shahbaz Ahmed": "spin",
    "M Siddharth": "spin",
    "WG Jacks": "spin",
    "M Markande": "spin",
    "LS Livingstone": "spin",
    "V Nigam": "spin",
    "V Viyaskanth": "spin",
    "Mayank Dagar": "spin",
    "R Parag": "spin",
    "Swapnil Singh": "spin",
    "Mohammad Nabi": "spin",
    "K Kartikeya": "spin",
    "MM Ali": "spin",
    "A Zampa": "spin",
    "MJ Suthar": "spin",
    "SZ Mulani": "spin",
    "Mujeeb Ur Rahman": "spin",
    "K Gowtham": "spin",
    "Abhishek Sharma": "spin",
    "AK Markram": "spin",
    "N Rana": "spin",
}
def populate_profiles():

    profiles = pd.read_csv(
        PROFILE_PATH
    )

    profiles["bowling_style"] = (
        profiles["bowling_style"]
        .fillna("unknown")
        .str.lower()
        .str.strip()
    )

    updated = 0

    for bowler, style in BOWLER_STYLES.items():

        mask = (
            profiles["bowler"] == bowler
        )

        if mask.any():

            profiles.loc[
                mask,
                "bowling_style"
            ] = style

            updated += 1

        else:

            print(
                f"Not found in dataset: {bowler}"
            )

    profiles.to_csv(
        PROFILE_PATH,
        index=False
    )

    print(
        f"Updated {updated} bowlers."
    )


if __name__ == "__main__":
    populate_profiles()