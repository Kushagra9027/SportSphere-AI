from data_loader import players, teams, venues
from services.entity_matcher import EntityMatcher


matcher = EntityMatcher(
    players=players,
    teams=teams,
    venues=venues
)


print("PLAYERS:", len(players))
print("TEAMS:", len(teams))
print("VENUES:", len(venues))


print("\nPlayer tests:")

print("Kohli ->", matcher.match_player("kohli"))
print("Bumrah ->", matcher.match_player("bumrah"))
print("Bumra ->", matcher.match_player("bumra"))


print("\nTeam tests:")

print("Mumbai ->", matcher.match_team("mumbai"))
print("Bengaluru ->", matcher.match_team("bengaluru"))


print("\nVenue tests:")

print("Wankhede ->", matcher.match_venue("wankhede"))