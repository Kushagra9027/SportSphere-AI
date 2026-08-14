from backend.services.entity_matcher import EntityMatcher


class EntityExtractor:

    def __init__(self, players=None, teams=None, venues=None):

        self.players = players or []
        self.teams = teams or []
        self.venues = venues or []

        self.matcher = EntityMatcher(
            players=self.players,
            teams=self.teams,
            venues=self.venues
        )

        self.player_aliases = {}
        self.team_aliases = {}
        self.venue_aliases = {}

        self._build_aliases()

    # =====================================================
    # NORMALIZATION
    # =====================================================

    def _normalize(self, text):

        return self.matcher._normalize(text)

    # =====================================================
    # ADD ALIAS
    # =====================================================

    def _add_alias(self, dictionary, alias, entity):

        alias = self._normalize(alias)

        if not alias:
            return

        if alias not in dictionary:
            dictionary[alias] = []

        if entity not in dictionary[alias]:

            dictionary[alias].append(entity)

    # =====================================================
    # BUILD ALIASES
    # =====================================================

    def _build_aliases(self):

        # -------------------------------------------------
        # PLAYER ALIASES
        # -------------------------------------------------

        for player in self.players:

            normalized = self._normalize(player)

            # Full dataset name
            self._add_alias(
                self.player_aliases,
                normalized,
                player
            )

            # Last name
            parts = normalized.split()

            if len(parts) >= 2:

                self._add_alias(
                    self.player_aliases,
                    parts[-1],
                    player
                )

        # -------------------------------------------------
        # TEAM ALIASES
        # -------------------------------------------------

        for team in self.teams:

            normalized = self._normalize(team)

            # Full team name
            self._add_alias(
                self.team_aliases,
                normalized,
                team
            )

            # Last word
            parts = normalized.split()

            if len(parts) >= 2:

                self._add_alias(
                    self.team_aliases,
                    parts[-1],
                    team
                )

        # -------------------------------------------------
        # COMMON IPL TEAM ALIASES
        # -------------------------------------------------

        team_aliases = {

            # RCB
            "rcb": "Royal Challengers Bengaluru",
            "royal challengers bangalore":
                "Royal Challengers Bengaluru",

            # CSK
            "csk": "Chennai Super Kings",

            # MI
            "mi": "Mumbai Indians",

            # KKR
            "kkr": "Kolkata Knight Riders",

            # SRH
            "srh": "Sunrisers Hyderabad",

            # RR
            "rr": "Rajasthan Royals",

            # DC
            "dc": "Delhi Capitals",

            # PBKS
            "pbks": "Punjab Kings",

            # GT
            "gt": "Gujarat Titans",

            # LSG
            "lsg": "Lucknow Super Giants"
        }

        for alias, entity in team_aliases.items():

            if entity in self.teams:

                self._add_alias(
                    self.team_aliases,
                    alias,
                    entity
                )

        # -------------------------------------------------
        # VENUE ALIASES
        # -------------------------------------------------

        venue_aliases = {

            "wankhede": "Wankhede Stadium",

            "wankhede stadium":
                "Wankhede Stadium",

            "chinnaswamy":
                "M Chinnaswamy Stadium",

            "chinnaswamy stadium":
                "M Chinnaswamy Stadium"
        }

        for venue in self.venues:

            normalized = self._normalize(venue)

            self._add_alias(
                self.venue_aliases,
                normalized,
                venue
            )

        for alias, entity in venue_aliases.items():

            if entity in self.venues:

                self._add_alias(
                    self.venue_aliases,
                    alias,
                    entity
                )

        # -------------------------------------------------
        # PLAYER FULL NAME ALIASES
        # -------------------------------------------------

        full_name_aliases = {

            "virat kohli":
                "V Kohli",

            "rohit sharma":
                "RG Sharma",

            "jasprit bumrah":
                "JJ Bumrah"
        }

        for alias, entity in full_name_aliases.items():

            if entity in self.players:

                self._add_alias(
                    self.player_aliases,
                    alias,
                    entity
                )

    # =====================================================
    # GENERATE QUESTION CANDIDATES
    # =====================================================

    def _generate_candidates(self, question):

        words = self._normalize(
            question
        ).split()

        candidates = []

        for size in [3, 2, 1]:

            for i in range(
                len(words) - size + 1
            ):

                phrase = " ".join(
                    words[i:i + size]
                )

                candidates.append(
                    (
                        i,
                        i + size,
                        phrase
                    )
                )

        # Prefer longer phrases first
        candidates.sort(
            key=lambda x: (
                x[1] - x[0]
            ),
            reverse=True
        )

        return candidates

    # =====================================================
    # EXACT ENTITY EXTRACTION
    # =====================================================

    def _extract_exact(
        self,
        question,
        aliases
    ):

        candidates = self._generate_candidates(
            question
        )

        used_ranges = []
        matches = []
        used_entities = set()

        for start, end, candidate in candidates:

            overlapping = False

            for used_start, used_end in used_ranges:

                if (
                    start < used_end
                    and end > used_start
                ):

                    overlapping = True
                    break

            if overlapping:
                continue

            if candidate not in aliases:
                continue

            entities = aliases[candidate]

            # ---------------------------------------------
            # Ambiguous entity
            # ---------------------------------------------

            if len(entities) > 1:

                matches.append({
                    "entity": None,
                    "score": 100,
                    "matched_alias": candidate,
                    "match_type": "ambiguous",
                    "candidates": entities
                })

                used_ranges.append(
                    (start, end)
                )

                continue

            # ---------------------------------------------
            # Exact entity
            # ---------------------------------------------

            entity = entities[0]

            if entity in used_entities:
                continue

            matches.append({
                "entity": entity,
                "score": 100,
                "matched_alias": candidate,
                "match_type": "exact"
            })

            used_entities.add(entity)

            used_ranges.append(
                (start, end)
            )

        return matches

    # =====================================================
    # PLAYER EXTRACTION
    # =====================================================

    def _extract_players(self, question):

        return self._extract_exact(
            question,
            self.player_aliases
        )

    # =====================================================
    # TEAM EXTRACTION
    # =====================================================

    def _extract_teams(self, question):

        return self._extract_exact(
            question,
            self.team_aliases
        )

    # =====================================================
    # VENUE EXTRACTION
    # =====================================================

    def _extract_venues(self, question):

        matches = self._extract_exact(
            question,
            self.venue_aliases
        )

        groups = {}

        for match in matches:

            entity = match.get("entity")

            if entity is None:
                continue

            normalized = self._normalize(
                entity
            )

            if "wankhede stadium" in normalized:

                key = "wankhede stadium"

            else:

                key = normalized

            if key not in groups:

                groups[key] = match

            elif len(entity) < len(
                groups[key]["entity"]
            ):

                groups[key] = match

        return list(
            groups.values()
        )

    # =====================================================
    # CONTEXT RESOLUTION
    # =====================================================

    def _resolve_context(
        self,
        question,
        players,
        teams,
        venues
    ):

        normalized_question = self._normalize(
            question
        )

        # Bengaluru can refer to the
        # Chinnaswamy venue in cricket context.
        if "bengaluru" in normalized_question:

            filtered_venues = [

                venue
                for venue in venues

                if "chinnaswamy" in
                self._normalize(
                    venue["entity"]
                )
            ]

            if filtered_venues:

                venues = filtered_venues

        return players, teams, venues

    # =====================================================
    # MAIN ENTITY EXTRACTION
    # =====================================================

    def extract_entities(self, question):

        players = self._extract_players(
            question
        )

        teams = self._extract_teams(
            question
        )

        venues = self._extract_venues(
            question
        )

        players, teams, venues = self._resolve_context(
            question,
            players,
            teams,
            venues
        )

        return {
            "players": players,
            "teams": teams,
            "venues": venues
        }