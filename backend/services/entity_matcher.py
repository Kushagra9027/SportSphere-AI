from rapidfuzz import process, fuzz
import re


class EntityMatcher:

    def __init__(self, players=None, teams=None, venues=None):

        self.players = players or []
        self.teams = teams or []
        self.venues = venues or []

        # Generate aliases and keep track of ambiguous aliases
        self.player_aliases, self.player_ambiguous = self._generate_aliases(
            self.players,
            use_last_name=True
        )

        self.team_aliases, self.team_ambiguous = self._generate_aliases(
            self.teams,
            use_last_name=False
        )

        self.venue_aliases, self.venue_ambiguous = self._generate_aliases(
            self.venues,
            use_last_name=False
        )

    # --------------------------------------------------
    # NORMALIZATION
    # --------------------------------------------------

    def _normalize(self, text):
        """
        Normalize text before matching.

        Examples:
            'V. Kohli' -> 'v kohli'
            'Wankhede Stadium' -> 'wankhede stadium'
            '  Bumrah  ' -> 'bumrah'
        """

        text = str(text).lower().strip()

        # Remove punctuation
        text = re.sub(r"[^\w\s]", "", text)

        # Remove multiple spaces
        text = re.sub(r"\s+", " ", text)

        return text

    # --------------------------------------------------
    # ALIAS GENERATION
    # --------------------------------------------------

    def _generate_aliases(self, entities, use_last_name=False):
        """
        Generate aliases for entities.

        For players:

            V Kohli
                -> v kohli
                -> kohli

            JJ Bumrah
                -> jj bumrah
                -> bumrah

        If an alias belongs to multiple entities,
        it is marked as ambiguous instead of randomly
        selecting one.
        """

        aliases = {}

        for entity in entities:

            normalized = self._normalize(entity)

            # Full entity name
            aliases.setdefault(
                normalized,
                []
            ).append(entity)

            # Player surname
            if use_last_name:

                parts = normalized.split()

                if len(parts) >= 2:

                    last_name = parts[-1]

                    aliases.setdefault(
                        last_name,
                        []
                    ).append(entity)

        clean_aliases = {}
        ambiguous_aliases = {}

        for alias, entity_list in aliases.items():

            # Remove duplicates
            unique_entities = list(set(entity_list))

            if len(unique_entities) == 1:

                # Safe alias
                clean_aliases[alias] = unique_entities[0]

            else:

                # Multiple entities share this alias
                ambiguous_aliases[alias] = unique_entities

        return clean_aliases, ambiguous_aliases

    # --------------------------------------------------
    # GENERIC MATCHING
    # --------------------------------------------------

    def _match(
        self,
        query,
        aliases,
        ambiguous_aliases,
        original_entities,
        score_cutoff=80
    ):
        """
        Match a query against entities.

        Matching order:

        1. Ambiguous exact match
        2. Exact alias
        3. Partial word match
        4. RapidFuzz fallback
        """

        query = self._normalize(query)

        if not query:
            return None

        # --------------------------------------------------
        # 1. AMBIGUOUS EXACT MATCH
        # --------------------------------------------------

        if query in ambiguous_aliases:

            return {
                "entity": None,
                "score": 100,
                "matched_alias": query,
                "match_type": "ambiguous",
                "candidates": ambiguous_aliases[query]
            }

        # --------------------------------------------------
        # 2. EXACT MATCH
        # --------------------------------------------------

        if query in aliases:

            return {
                "entity": aliases[query],
                "score": 100,
                "matched_alias": query,
                "match_type": "exact"
            }

        # --------------------------------------------------
        # 3. PARTIAL WORD MATCH
        # --------------------------------------------------

        partial_matches = []

        for entity in original_entities:

            normalized_entity = self._normalize(entity)

            entity_words = normalized_entity.split()

            # Example:
            #
            # query = "mumbai"
            # entity = "mumbai indians"
            #
            # -> match
            if query in entity_words:

                partial_matches.append(entity)

        # Only accept partial match if it is unique
        if len(partial_matches) == 1:

            return {
                "entity": partial_matches[0],
                "score": 95,
                "matched_alias": query,
                "match_type": "partial"
            }

        # --------------------------------------------------
        # 4. RAPIDFUZZ FALLBACK
        # --------------------------------------------------

        if not aliases:
            return None

        result = process.extractOne(
            query,
            aliases.keys(),
            scorer=fuzz.WRatio,
            score_cutoff=score_cutoff
        )

        if result is None:
            return None

        matched_alias, score, _ = result

        return {
            "entity": aliases[matched_alias],
            "score": score,
            "matched_alias": matched_alias,
            "match_type": "fuzzy"
        }

    # --------------------------------------------------
    # PLAYER MATCHING
    # --------------------------------------------------

    def match_player(self, query, score_cutoff=80):

        return self._match(
            query=query,
            aliases=self.player_aliases,
            ambiguous_aliases=self.player_ambiguous,
            original_entities=self.players,
            score_cutoff=score_cutoff
        )

    # --------------------------------------------------
    # TEAM MATCHING
    # --------------------------------------------------

    def match_team(self, query, score_cutoff=80):

        return self._match(
            query=query,
            aliases=self.team_aliases,
            ambiguous_aliases=self.team_ambiguous,
            original_entities=self.teams,
            score_cutoff=score_cutoff
        )

    # --------------------------------------------------
    # VENUE MATCHING
    # --------------------------------------------------

    def match_venue(self, query, score_cutoff=80):

        return self._match(
            query=query,
            aliases=self.venue_aliases,
            ambiguous_aliases=self.venue_ambiguous,
            original_entities=self.venues,
            score_cutoff=score_cutoff
        )