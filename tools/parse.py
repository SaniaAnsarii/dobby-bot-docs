import re, json, sys

src = open(sys.argv[1], encoding="utf-8").read().splitlines()
HDR = re.compile(r"^(\S+)\s+(.+?) — (Member|Staff / Moderation|Administrator) Commands(?: \(\d+\))?$")
PERM = {"Member": "member", "Staff / Moderation": "staff", "Administrator": "admin"}
GENERIC = "Use the command with the required values"

# ---------- section -> (tab, group) ----------
SEC = {
 ("General","member"):("general","General"), ("Profile","member"):("general","Profile"),
 ("Message Activity","member"):("general","Message activity"),
 ("Welcome & Invites","member"):("general","Invites"), ("Valids","member"):("general","Valids"),
 ("Suggestions","member"):("general","Suggestions"), ("Tickets","member"):("general","Tickets"),
 ("Voice Channels","member"):("general","Voice channels"), ("Polls","member"):("general","Polls"),
 ("Secret Santa","member"):("general","Secret Santa"),
 ("Economy","member"):("economy","Wallet & earning"), ("Shop","member"):("economy","Shop"),
 ("ShopRemaining","member"):("economy","Shop"),
 ("CommunityEconomyExtras","member"):("economy","Extras & business"),
 ("EconomyAdditions","member"):("economy","Extras & business"),
 ("Gambling","member"):("economy","Gambling"),
 ("Robbery & Protection","member"):("economy","Robbery & protection"),
 ("Bounty & Hitman","member"):("economy","Bounties & hitman"),
 ("GIF Management","member"):("fun","GIF setup"), ("GIF Management","staff"):("fun","GIF setup"),
 ("GIF Management","admin"):("fun","GIF setup"),
 ("Relationships & Daily Quests","member"):("social",None),
 ("Relationships & Daily Quests","staff"):("social","Profiles, quests & settings"),
 ("Giveaways","member"):("giveaways","Joining & checking"),
 ("Giveaways","staff"):("giveaways","Hosting & managing"),
 ("Tool Giveaways","member"):("giveaways","Big (tool) giveaways"),
 ("Tool Giveaways","staff"):("giveaways","Big (tool) giveaways"),
 ("Hay Day Post Builder","member"):("trading","Post builder"),
 ("Trade History","member"):("trading","Trade history"), ("Trade History","admin"):("trading","Trade history"),
 ("Trading Clients","member"):("trading","Trading clients"), ("Trading Clients","admin"):("trading","Trading clients"),
 ("Market Prices","member"):("trading","Market prices"), ("Market Prices","staff"):("trading","Market prices"),
 ("Blacklisted Tags","staff"):("trading","Blacklisted tags"),
 ("Leaderboards","member"):("leaderboards",None),
}
GAME_SECS = {"Games","PvPGames","QuizChallenge","WordChainGame","UniversalGameStop","StealingBundle","Game Channels"}
STAFF_NAMES = {"General":"Staff guide","Economy":"Economy channels","Moderation":"Moderation","AutoMod":"AutoMod",
 "Verification":"Verification","Tickets":"Tickets","Voice Channels":"Voice channels","Reaction Roles":"Reaction roles",
 "Valids":"Valids","Suggestions":"Suggestions","Notifications":"Notifications","Server Logs":"Server logs",
 "StaffRoles":"Staff & champion roles","WeeklyChampionRoles":"Staff & champion roles"}
ADMIN_NAMES = {"General":"Admin guide","Economy":"Economy","Shop":"Shop","Administration":"Levels, XP & valids",
 "Custom Commands":"Custom commands","Auto Replies":"Auto replies & roles","Auto Roles":"Auto replies & roles",
 "Level Roles":"Auto replies & roles","Welcome & Invites":"Welcome & leave messages","Notifications":"Logs & notifications",
 "Server Logs":"Logs & notifications","Backups":"Backups"}

def groups(d):
    out = {}
    for g, names in d.items():
        for n in names.split():
            out[n] = g
    return out

GAMES = groups({
 "Picture guessing": "amphibian animal anime bird capital car celebrity city country football insect landmark logo mammal marine movie nature painting reptile rodent series spider videogame",
 "Flag quiz": "flag flaghard flagstop",
 "Card games": "bhabhi cardextrastop cardhighlow cardpairstop cardsevens cardshowdownstop cardtrickstop cardwar cheat crazy8 extracardstop gofish hearts oldmaid poker president rummy rummystop solitaire spades teenpatti",
 "Board games": "connect4 ttt connect5 gomoku reversi",
 "PvP duels": "duel hangmanduel mathduel numberduel rpspvp move pvpstop",
 "Quick 1v1 battles": "armwrestle buttonrace challenge coinbattle dancebattle dobyfight mathrace quickdraw race reactionrace roastbattle rps staringcontest typefast",
 "Party & multiplayer": "horserace mafia uno skribbl deal hotseat",
 "Word games": "scramble wordle wordlestop wordchain wordchainstop",
 "Trivia & quiz": "trivia triviabattle quiz quizcount quizdelete quizimport quizreport quizstats quizstop guessnumber",
 "Solo & casual": "fish fishlures treasure stealingbundle stealingbundlestop",
 "Prompts (truth, dare & more)": "dare truth truthdare neverhaveiever wyr question",
 "Game setup & control": "addpic setpic wrongpic photostatus gamestop stop gamechannel",
})
GAME_LABEL = {}
for k, v in {
 "Rummy":"rummy rummystop", "Wordle":"wordle wordlestop", "Word Chain":"wordchain wordchainstop",
 "Quiz Challenge":"quiz quizcount quizdelete quizimport quizreport quizstats quizstop",
 "Fishing":"fish fishlures", "Stealing Bundle":"stealingbundle stealingbundlestop",
 "Duel (coin stakes)":"duel", "Flags":"flag flaghard flagstop", "Extra Card":"cardextrastop extracardstop",
 "PvP game controls":"move pvpstop", "Picture admin tools":"addpic setpic wrongpic photostatus",
 "Stopping games":"gamestop stop", "Game channels":"gamechannel", "Truth or dare":"truth dare truthdare",
}.items():
    for n in v.split(): GAME_LABEL[n] = k

FUN = groups({
 "Affection & romance": "hug cuddle kiss holdhands love propose flowers blush wink simp lick sleepwith massage tuckin boop pat pet tickle",
 "Friendly & supportive": "hugattack comfort sharefood feed coffee gift highfive highfive2 handshake wave waveat dance carry protect dobyprotect heal revive bless pray salute bow applaud clap cheer celebrate crown laugh cry wake pillowfight ticklefight",
 "Attacks & combat": "bite bonk punch slap smack kick dropkick uppercut karate headbutt suplex chokeslam slam tackle wrestle shove throw trip yeet squish splash stab shoot kill fight funduel smite zap meteor explode launch burn freeze nuke counter dodge escape funrevenge",
 "Magic & chaos": "curse haunt exorcise mindcontrol portal teleport summon transform clone vanish banish kidnap chase stalk hide funspin",
 "Teasing & reactions": "flex annoy boo cringe facepalm ignore block reject mock laughat tease roast dobyroast point stare scare sus beg confess judge dobyjudge steal poke",
 "Fake punishments": "arrest police fbi fakeban fakekick timeoutfake fine court sentence interrogate funjail jailm punish wanted",
 "Meters & scores": "bestie chaos compatibility cute danger enemy evil friendly friendship lovecheck loyalty luck ship smart suslevel toxic trust villain rate",
 "Generators & fortunes": "askdoby dobychoose deathcause fate fortune future job superpower title villainname dailyfortune dailyroast",
 "Server picks": "dailycouple dailyhero dailymenace dailyrival dailyvictim hero luckiest unluckiest maincharacter menace npc randommember victim",
 "Battle stats": "achievements battlestats duelstats fightstats losses streak wins interactions",
})
SOCIAL = groups({
 "Romance": "date engage marry openrelation poly situationship",
 "Family": "adopt adoptme aunt brother cousin daughter father godparent mother sister son stepbrother stepfather stepmother stepsister twin uncle",
 "Friends": "bestfriend friend",
 "Profiles, quests & settings": "quest relationship relhistory relsettings tree unrelation helprelation relreset",
})
LB = groups({
 "Overview & ranks": "helplb leaderboard myrank rank levellb xplb validslb",
 "Economy & crime": "wealthlb topearners topgamblers topgivers toprobbers toptargets topvictims topworkers jaillb hitmanlb stealingbundlelb",
 "Games": "battlelb cardextralb cardlb cardpairlb cardshowdownlb cardtricklb extracardlb connect4lb duellb fightlb fishlb flaglb gamelb horseracelb landmarklb logolb movielb pvplb quizlb scramblelb tttlb wordlelb",
 "Social & activity": "familylb msglb invitelb suggestionleaderboard",
 "Giveaways & trading": "donationlb giveawaylb winnerlb traderlb",
})

D = {}
def add(text):
    for line in text.strip().splitlines():
        k, v = line.split("|", 1)
        D[k.strip()] = v.strip()
add("""
ping|Check that Dobby is online and see its response time.
profile|Show your profile card, or another member's.
balance|Show the wallet and bank balance for you or a member.
daily|Claim your daily coin reward.
deposit|Move coins from your wallet into your bank, where robbers can't reach them.
economyhelp|Show a quick guide to how the economy works.
pay|Send coins from your wallet to another member.
salarylist|List the roles that earn a salary and how much each pays.
skipcooldown|Pay to skip the cooldown on an economy action (such as work).
trackwallet|Watch a member's wallet and get told when it changes.
withdraw|Move coins from your bank back into your wallet.
work|Work a shift to earn coins (has a cooldown).
buy|Buy an item from the shop, optionally more than one.
giftitem|Gift an item from your inventory to another member.
shop|Browse the server shop.
shopmute|Use a purchased mute item on a member for a set time.
blackjackpractice|Play Blackjack for practice, with no coins at stake.
amphibian|Guess the amphibian from a picture. Play 1–30 rounds.
bird|Guess the bird from a picture. Play 1–30 rounds.
insect|Guess the insect from a picture. Play 1–30 rounds.
mammal|Guess the mammal from a picture. Play 1–30 rounds.
reptile|Guess the reptile from a picture. Play 1–30 rounds.
rodent|Guess the rodent from a picture. Play 1–30 rounds.
spider|Guess the spider from a picture. Play 1–30 rounds.
bhabhi|Start a game of Bhabhi (Thulla), the classic card-shedding game.
cardextrastop|Stop the running Extra Card game in this channel.
extracardstop|Stop the running Extra Card game in this channel (same as &cardextrastop).
cardhighlow|Start a card High-Low game: guess if the next card is higher or lower.
cardpairstop|Stop the running card Pairs game in this channel.
cardsevens|Start a game of Sevens (card sequences built out from the 7s).
cardshowdownstop|Stop the running card Showdown game in this channel.
cardtrickstop|Stop the running card Tricks game in this channel.
cardwar|Start a game of War: highest card wins the round.
cheat|Start a game of Cheat (Bluff): play cards face down and call out liars.
crazy8|Start a game of Crazy Eights.
gofish|Start a game of Go Fish.
hearts|Start a game of Hearts.
oldmaid|Start a game of Old Maid.
poker|Start a poker game.
president|Start a game of President.
rummy|Start a game of Rummy.
rummystop|Stop the running Rummy game in this channel.
solitaire|Play a game of Solitaire.
spades|Start a game of Spades.
teenpatti|Start a game of Teen Patti.
duel|Challenge a member to a duel, optionally with a coin stake.
duel accept|Accept a duel challenge from a member.
duel decline|Decline a duel challenge from a member.
wordle|Start a Wordle game. Unlimited players; the starter approves newcomers once per game.
wordlestop|End the Wordle game (starter or admin).
jail|Check whether you're in jail after a failed robbery, and how long is left.
robsettings|View or change your robbery and protection settings.
gchannel|Show the channel where giveaways are posted.
ghelp|Show help for the giveaway commands.
ginfo|Show details for one giveaway by ID or message.
glist|List giveaways, optionally filtered by status (active, ended…).
gmanager|Show which role can manage giveaways.
gstats|Show giveaway stats for you or a member.
gtemplate|Show giveaway template commands.
gtemplate list|List saved giveaway templates.
gwinners|Show giveaways you or a member have won.
cardextralb|Extra Card game leaderboard.
cardlb|Overall card games leaderboard.
cardpairlb|Card Pairs leaderboard.
cardshowdownlb|Card Showdown leaderboard.
cardtricklb|Card Tricks leaderboard.
extracardlb|Extra Card leaderboard (same as &cardextralb).
leaderboard|Combined server leaderboard.
levellb|Top members by level.
myrank|Show your own position on the leaderboards.
pvplb|PvP games leaderboard, for all games or one game.
quizlb|Quiz leaderboard for a period (all, weekly…).
rank|Show the rank of you or a member.
stealingbundlelb|Stealing Bundle leaderboard.
suggestionleaderboard|Members with the most suggestions.
validslb|Top members by valids.
wealthlb|Richest members by total coins.
wordlelb|Wordle wins since the last restart.
xplb|Top members by XP.
ct|Secret Santa list, page by page.
ticketclose|Close the ticket you're in.
tickethelp|Show help for tickets.
vcaccess|Check whether you have access to voice channels.
voicecheck|Check your temporary voice room.
voicestatus|Show the status of the temporary voice system.
validchannel|Show which channel is set up for valids.
suggest|Post a suggestion for the server.
suggestanonymous|Post a suggestion without your name on it.
suggestionhelp|Show how suggestions work.
suggestionstats|Show suggestion stats for you or a member.
suggestionstatus|Show whether suggestions are switched on and where they go.
background|Show profile backgrounds you can use or buy.
background buy|Buy a profile background by name.
economyoverview|Show an overview of the server economy.
weeklychampions|Show this week's champions.
business|Show your business and its earnings.
business buy|Buy a business that earns coins over time.
business collect|Collect the coins your business has earned.
connect5|Challenge a member to Connect Five.
gomoku|Challenge a member to Gomoku (five in a row).
hangmanduel|Challenge a member to a Hangman duel.
mathduel|Challenge a member to a math duel.
move|Make your move in the current PvP game.
numberduel|Challenge a member to a number-guessing duel.
pvpstop|Stop your current PvP game.
reversi|Challenge a member to Reversi (Othello).
rpspvp|Challenge a member to best-of rock-paper-scissors.
quiz|Start a quiz challenge, with optional settings.
quizcount|Show how many quiz questions are stored.
quizdelete|Delete a quiz question by its ID.
quizimport|Import quiz questions.
quizreport|Report a problem with the current quiz question.
quizstats|Show quiz stats for you or a member.
quizstop|Stop the running quiz.
claimchallenge|Claim the reward for a finished weekly challenge by its number.
deals|Show today's shop deals.
weeklychallenges|Show this week's challenges and your progress.
wishlist|Show your shop wishlist.
wishlist add|Add an item to your wishlist.
wishlist remove|Remove an item from your wishlist.
stealingbundle|Start a Stealing Bundle game.
stealingbundlestop|Stop the running Stealing Bundle game.
stop|End the active game in this channel (starter or admin). Typing just "stop" also works.
wordchain|Start a Word Chain game: each word starts with the last letter of the one before.
wordchainstop|Stop the running Word Chain game.
economychannelstatus|Show which channels are set for banking commands.
gaddtime|Add time to a running giveaway.
gcancel|Cancel a giveaway.
gchanneloff|Turn off the set giveaway channel.
gdelete|Delete a giveaway.
gdelivered|Mark a giveaway prize as delivered to a winner.
gend|End a giveaway now and pick winners.
gentries|List the entries in a giveaway.
gmanageroff|Remove the giveaway manager role.
gpause|Pause a giveaway.
gremovetime|Take time off a running giveaway.
greroll|Pick new winners for an ended giveaway.
gresume|Resume a paused giveaway.
gsetchannel|Set the channel giveaways post in.
gsetlog|Set the giveaway log channel.
gsetmanager|Set the role allowed to manage giveaways.
gtemplate create|Save a giveaway as a reusable template.
gtemplate delete|Delete a giveaway template.
ban|Ban a member, with an optional reason.
clearwarnings|Clear all warnings for a member.
modkick|Kick a member from the server, with an optional reason.
removewarn|Remove one warning from a member by its ID.
timeout|Time out (mute) a member for a number of minutes.
unban|Unban a user by their ID.
untimeout|Remove a member's timeout.
warn|Warn a member, with an optional reason.
warnings|List a member's warnings.
automod|Show AutoMod settings and options.
automodaction|Set what AutoMod does to rule breakers (with timeout length).
automodexempt|Show AutoMod exemptions.
automodexempt channel|Exempt a channel from AutoMod.
automodexempt role|Exempt a role from AutoMod.
automodexempt user|Exempt a member from AutoMod.
automodlogs|Set the channel for AutoMod logs.
automodreset|Reset AutoMod to its default settings.
automodstats|Show AutoMod statistics.
automodstatus|Show whether AutoMod is on and how it's set up.
badwords|Show the blocked-words list.
badwords add|Add a word to the blocked list.
badwords remove|Remove a word from the blocked list.
massmentionstatus|Show the mass-mention mute settings.
setmuterole|Set the role AutoMod uses to mute.
lockunverified|Lock unverified members to the welcome, rules and verification channels (plus any extras).
profileupdatepanel|Post the profile-update panel in a channel.
setverificationmod|Set the verification moderator role.
setverificationreview|Set the channel where verifications are reviewed.
syncunverified|Re-sync channel access for unverified members.
unlockunverified|Remove the unverified-member channel lock.
verificationmod|Show the verification moderator role.
verificationmodoff|Remove the verification moderator role.
verificationoff|Turn verification off.
verificationstatus|Show how verification is set up.
verifypanel|Post the verification panel in a channel.
verifysetup|Set up verification: verified role, plus optional unverified role, log, review channel and mod role.
ticketadd|Add a member to the current ticket.
ticketclaim|Claim the current ticket as the staff member handling it.
ticketdelete|Delete the current ticket.
ticketpanel|Post a ticket panel with a button, with an optional custom message.
ticketremove|Remove a member from the current ticket.
ticketrename|Rename the current ticket.
ticketsetup|Set up tickets: category, staff role and optional log channel.
ticketstatus|Show how tickets are set up.
setvcaccess|Set the role needed to use voice channels.
vcaccessoff|Remove the voice access role requirement.
voiceoff|Turn off the temporary voice system.
voicepanel|Post the voice room control panel in a channel.
voicesetupcustom|Set up temporary voice rooms with your own category, lobby, limits and name template.
rradd|Add a reaction role to a message.
rrclear|Remove all reaction roles from a message.
rrhelp|Show help for reaction roles.
rrlist|List the reaction roles on a message.
rrmode|Set the reaction role mode for a message (e.g. unique or normal).
rrremove|Remove one reaction role from a message.
clearvalidchannel|Turn off the valids channel.
setvalidchannel|Set the channel used for valids.
suggestionoff|Turn suggestions off.
suggestionsetup|Set up suggestions: channel, optional staff role, log channel and cooldown.
notifications|Show the notifications channel.
logsettings|Show server log settings.
staffroles|Show or set the staff roles.
championroles|Show the weekly champion role settings.
championroles off|Turn weekly champion roles off.
championroles on|Turn weekly champion roles on.
championroles sync|Re-sync weekly champion roles now.
addbank|Add coins to a member's bank.
addmoney|Add coins to a member's wallet.
cleareconomychannels|Remove the banking channel restriction.
removebank|Take coins from a member's bank.
removemoney|Take coins from a member's wallet.
removesalary|Remove the salary from a role.
resetmoney|Reset a member's coins.
salarymode|Set how salaries are paid out.
setbank|Set a member's bank balance.
seteconomychannels|Set the two channels where banking commands work.
setmoney|Set a member's wallet balance.
setsalary|Set the salary for a role.
expiryalerts|Show or change alerts for expiring shop items.
setshopchannel|Set the shop channel.
shopadmin|Open the shop admin panel.
shopadmin add|Add an item to the shop.
shopadmin edit|Edit a field on a shop item.
shopadmin give|Give a member a shop item.
shopadmin list|List all shop items.
shopadmin log|Set the shop log channel.
shopadmin remove|Remove an item from the shop.
shopadmin resetdefaults|Reset the shop to its default items.
shopadmin role|Sell a role in the shop.
shopadmin stock|Set the stock for an item.
shopadmin take|Take a shop item from a member.
shopapprove|Approve a pending shop order.
shoporderchannel|Set the channel for shop orders.
shoporders|List pending shop orders.
shopreject|Reject a pending shop order.
givelevel|Give levels to a member.
givevalid|Give valids to a member.
givexp|Give XP to a member.
removevalid|Remove valids from a member.
removexp|Remove XP from a member.
resetlevel|Reset a member's level.
resetvalid|Reset a member's valids.
resetxp|Reset a member's XP.
setlevel|Set a member's level.
setvalid|Set a member's valids.
setxp|Set a member's XP.
autoreplyoff|Remove the auto reply from a channel.
autoreplyshow|Show the auto reply for a channel.
autorole|Set the role given to new members automatically.
autoroleoff|Turn the auto role off.
autorolestatus|Show the auto role setting.
checkroles|Check the level roles setup.
syncrole|Re-sync level roles for a member.
goodbyemessage|Set the goodbye message.
goodbyeoff|Turn goodbye messages off.
joinlogoff|Turn the join log off.
leavelogoff|Turn the leave log off.
refreshinvites|Refresh invite tracking.
setgoodbye|Set the goodbye channel.
setjoinlog|Set the join log channel.
setleavelog|Set the leave log channel.
setwelcome|Set the welcome channel.
testjoinlog|Send a test join log.
testleavelog|Send a test leave log.
testwelcome|Send a test welcome message.
welcomeoff|Turn welcome messages off.
welcomestatus|Show welcome message settings.
notificationsoff|Turn the notifications channel off.
setnotifications|Set the notifications channel.
disablelog|Turn server logs off.
setlog|Set the server log channel.
testdeletelog|Send a test delete log.
backup|Show backup commands.
backup create|Create a server backup.
backup delete|Delete a backup.
backup help|Show help for backups.
backup info|Show details for a backup.
backup list|List saved backups.
backup restore|Restore a backup (merge by default).
""")

def key_of(usage):
    if usage.startswith("stop or &stop"): return "stop"
    toks = usage.lstrip("&").split()
    k = [toks[0]]
    for t in toks[1:]:
        if re.fullmatch(r"[a-z][a-z|]*", t): k.append(t)
        else: break
    if k[0] == "addpic": return "addpic"
    return " ".join(k)

cmds = []; sec = None; perm = None; missing = []
for raw in src:
    line = raw.strip()
    m = HDR.match(line)
    if m:
        sec, perm = m.group(2).strip(), PERM[m.group(3)]; continue
    if not sec or not (line.startswith("&") or line.startswith("stop or &stop")): continue
    parts = line.split(" — ")
    head, desc = parts[0], parts[-1]
    note = " — ".join(parts[1:-1])
    aliases = []
    if "• aliases:" in head:
        head, al = head.split("• aliases:", 1)
        aliases = [a.strip() for a in al.split(",") if a.strip()]
    usage = re.sub(r"\s+", " ", head).strip()
    key = key_of(usage)
    base = key.split()[0]
    example = ""
    em = re.search(r"(?:Example|Usage):\s*(&\S.*)$", desc)
    if em:
        example = em.group(1).strip().rstrip(".")
        desc = desc[:em.start()].strip()
    generic = desc.startswith(GENERIC) or not desc
    if generic:
        desc = D.get(key) or D.get(base) or ""
        if not desc: missing.append(key)
    cperm = "admin" if desc.startswith("Admin:") else perm
    if note and not generic and note.lower() not in desc.lower():
        desc = (desc + " " + note[0].upper() + note[1:] + ".").strip()
    if usage == "&wordle": pass
    # tab/group
    game = ""
    if sec in GAME_SECS:
        tab, grp = "games", GAMES.get(base)
        game = GAME_LABEL.get(base, "")
    elif sec == "Fun & Interactions":
        tab, grp = "fun", FUN.get(base)
    elif (sec, perm) in SEC:
        tab, grp = SEC[(sec, perm)]
        if tab == "social" and grp is None: grp = SOCIAL.get(base)
        if tab == "leaderboards": grp = LB.get(base)
    elif perm == "staff":
        tab, grp = "staff", STAFF_NAMES.get(sec)
    elif perm == "admin":
        tab, grp = "admin", ADMIN_NAMES.get(sec)
    else:
        tab, grp = None, None
    if not tab or not grp:
        print("UNMAPPED", sec, perm, key, file=sys.stderr)
    # tidy usages
    usage = usage.replace("&addpic landmark Burj Khalifa (+ JPG/WebP photo attached, admin)", "&addpic <game> <answer> (+ attach a JPG/WebP photo)")
    usage = usage.replace("stop or &stop", "&stop")
    if key in ("wordle", "wordlestop"): usage = "&" + key
    usage = re.sub(r"^&(acceptbounty|claimbounty) 2$", r"&\1 <number>", usage)
    usage = usage.replace("#games-cmd", "<#channel>")
    cmds.append(dict(u=usage, k=key, a=aliases, d=desc, e=example, p=cperm, t=tab, g=grp, gm=game))

if missing: print("MISSING DESC", missing, file=sys.stderr)
seen = set(); dup = [c["u"] for c in cmds if (c["u"] in seen or seen.add(c["u"]))]
if dup: print("DUP", dup, file=sys.stderr)
print(len(cmds), "commands", file=sys.stderr)
from collections import Counter
print(Counter(c["t"] for c in cmds), file=sys.stderr)
json.dump(cmds, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
