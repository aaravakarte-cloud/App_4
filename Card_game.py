import random
import streamlit as st

# -----------------------------
# Core Card / Deck System (adapted)
# -----------------------------
SUITS = ["Spades", "Hearts", "Diamonds", "Clubs"]
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "Jack", "Queen", "King", "Ace"]

SUIT_POWER = {"Spades": 4, "Hearts": 3, "Diamonds": 2, "Clubs": 1}
BLACKJACK_VALUES = {
    "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9, "10": 10,
    "Jack": 10, "Queen": 10, "King": 10, "Ace": 11
}

SUIT_SYMBOL = {"Spades": "♠", "Hearts": "♥", "Diamonds": "♦", "Clubs": "♣"}
SUIT_COLOR = {"Spades": "#111827", "Clubs": "#111827", "Hearts": "#b91c1c", "Diamonds": "#b91c1c"}


class Card:
    def __init__(self, suit: str, rank: str):
        self.Suit = suit
        self.Rank = rank

    def label(self) -> str:
        return f"{self.Rank} {SUIT_SYMBOL[self.Suit]}"

    def short(self) -> str:
        return f"{self.Rank}{SUIT_SYMBOL[self.Suit]}"

    def suit_power(self) -> int:
        return SUIT_POWER[self.Suit]


class Deck:
    def __init__(self):
        self.cards = [Card(s, r) for s in SUITS for r in RANKS]

    def shuffle(self):
        random.shuffle(self.cards)

    def deal(self, num: int):
        hand = []
        for _ in range(num):
            if self.cards:
                hand.append(self.cards.pop())
        return hand


# -----------------------------
# UI helpers
# -----------------------------
def init_state():
    if "deck" not in st.session_state:
        st.session_state.deck = None

    if "log" not in st.session_state:
        st.session_state.log = []

    if "arcade_mode" not in st.session_state:
        st.session_state.arcade_mode = "Deal 5"

    if "score_player" not in st.session_state:
        st.session_state.score_player = 0
    if "score_cpu" not in st.session_state:
        st.session_state.score_cpu = 0
    if "score_ties" not in st.session_state:
        st.session_state.score_ties = 0

    # High Suit Battle state
    if "battle_player_card" not in st.session_state:
        st.session_state.battle_player_card = None
    if "battle_cpu_card" not in st.session_state:
        st.session_state.battle_cpu_card = None
    if "battle_done" not in st.session_state:
        st.session_state.battle_done = False

    # Blackjack state
    if "bj_deck" not in st.session_state:
        st.session_state.bj_deck = None
    if "bj_player" not in st.session_state:
        st.session_state.bj_player = []
    if "bj_dealer" not in st.session_state:
        st.session_state.bj_dealer = []
    if "bj_done" not in st.session_state:
        st.session_state.bj_done = False
    if "bj_message" not in st.session_state:
        st.session_state.bj_message = ""


def add_log(msg: str):
    st.session_state.log.insert(0, msg)


def new_deck() -> Deck:
    d = Deck()
    d.shuffle()
    return d


def card_html(card: Card) -> str:
    color = SUIT_COLOR[card.Suit]
    symbol = SUIT_SYMBOL[card.Suit]
    return f"""
    <div style="
        width:120px;height:170px;
        border-radius:18px;
        border:2px solid rgba(0,0,0,0.15);
        box-shadow:0 10px 22px rgba(0,0,0,0.12);
        padding:12px;
        background:linear-gradient(180deg,#ffffff,#f7f7fb);
        display:flex;flex-direction:column;justify-content:space-between;
        font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto;">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;">
            <div style="font-size:22px;font-weight:800;color:{color};line-height:1;">
                {card.Rank}
            </div>
            <div style="font-size:22px;font-weight:800;color:{color};line-height:1;">
                {symbol}
            </div>
        </div>
        <div style="text-align:center;font-size:54px;font-weight:900;color:{color};">
            {symbol}
        </div>
        <div style="text-align:right;font-size:18px;font-weight:700;color:rgba(17,24,39,0.7);">
            {card.Suit}
        </div>
    </div>
    """


def show_hand(cards, title=None):
    if title:
        st.markdown(f"### {title}")
    if not cards:
        st.write("—")
        return
    cols = st.columns(min(len(cards), 6))
    for i, c in enumerate(cards):
        with cols[i % len(cols)]:
            st.markdown(card_html(c), unsafe_allow_html=True)


def blackjack_total(hand):
    # Aces can be 11 or 1
    total = 0
    aces = 0
    for card in hand:
        total += BLACKJACK_VALUES[card.Rank]
        if card.Rank == "Ace":
            aces += 1
    while total > 21 and aces > 0:
        total -= 10
        aces -= 1
    return total


# -----------------------------
# Game modes
# -----------------------------
def mode_deal_5():
    st.subheader("🖐️ Deal 5 Cards")
    st.caption("Hit the button and get a fresh 5-card hand from a shuffled deck.")

    if st.button("🎴 Deal 5", use_container_width=True):
        d = new_deck()
        hand = d.deal(5)
        add_log("🖐️ Dealt 5 cards.")
        st.session_state.deal5_hand = hand

    hand = st.session_state.get("deal5_hand", [])
    show_hand(hand, "Your Hand")


def mode_high_suit_battle():
    st.subheader("⚔️ High Suit Battle")
    st.caption("You and the computer each draw 1 card. **Highest suit power wins**: Spades > Hearts > Diamonds > Clubs.")

    if st.button("🎲 Draw Cards", use_container_width=True):
        d = new_deck()
        p = d.deal(1)[0]
        cpu = d.deal(1)[0]
        st.session_state.battle_player_card = p
        st.session_state.battle_cpu_card = cpu
        st.session_state.battle_done = True

        add_log(f"🦸 You drew {p.short()} ({p.Suit})")
        add_log(f"🤖 CPU drew {cpu.short()} ({cpu.Suit})")

        if p.suit_power() > cpu.suit_power():
            st.session_state.score_player += 1
            add_log("✅ You win the battle!")
        elif p.suit_power() < cpu.suit_power():
            st.session_state.score_cpu += 1
            add_log("❌ CPU wins the battle!")
        else:
            st.session_state.score_ties += 1
            add_log("➖ It's a tie!")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Player Wins", st.session_state.score_player)
    with c2:
        st.metric("CPU Wins", st.session_state.score_cpu)
    with c3:
        st.metric("Ties", st.session_state.score_ties)

    st.divider()

    p = st.session_state.battle_player_card
    cpu = st.session_state.battle_cpu_card

    if p and cpu and st.session_state.battle_done:
        colL, colR = st.columns(2)
        with colL:
            show_hand([p], "🦸 Your Card")
            st.write(f"Suit Power: **{p.suit_power()}**")
        with colR:
            show_hand([cpu], "🤖 CPU Card")
            st.write(f"Suit Power: **{cpu.suit_power()}**")

        # winner banner
        if p.suit_power() > cpu.suit_power():
            st.success("You win! 🎉")
        elif p.suit_power() < cpu.suit_power():
            st.error("CPU wins! 😈")
        else:
            st.info("Tie! 🤝")
    else:
        st.info("Click **Draw Cards** to start a battle.")


def start_blackjack():
    st.session_state.bj_deck = new_deck()
    st.session_state.bj_player = st.session_state.bj_deck.deal(2)
    st.session_state.bj_dealer = st.session_state.bj_deck.deal(2)
    st.session_state.bj_done = False
    st.session_state.bj_message = ""
    add_log("🃏 Blackjack started: 2 cards to you, 2 to dealer.")


def finish_blackjack():
    # Dealer draws to 17
    while blackjack_total(st.session_state.bj_dealer) < 17:
        st.session_state.bj_dealer.extend(st.session_state.bj_deck.deal(1))

    p_total = blackjack_total(st.session_state.bj_player)
    d_total = blackjack_total(st.session_state.bj_dealer)

    if d_total > 21:
        st.session_state.bj_message = "Dealer busts — **You win!** 🏆"
        st.session_state.score_player += 1
        add_log("🏆 Blackjack: Dealer busts. You win!")
    elif d_total > p_total:
        st.session_state.bj_message = "Dealer wins. 😈"
        st.session_state.score_cpu += 1
        add_log("❌ Blackjack: Dealer wins.")
    elif d_total < p_total:
        st.session_state.bj_message = "You win! 🏆"
        st.session_state.score_player += 1
        add_log("🏆 Blackjack: You win!")
    else:
        st.session_state.bj_message = "Tie. 🤝"
        st.session_state.score_ties += 1
        add_log("➖ Blackjack: Tie.")

    st.session_state.bj_done = True


def mode_blackjack():
    st.subheader("🃏 Mini Blackjack (21)")
    st.caption("Get as close to 21 as possible without going over. Dealer hits until 17+.")

    top = st.columns([1, 1])
    with top[0]:
        if st.button("🆕 New Blackjack Round", use_container_width=True):
            start_blackjack()
    with top[1]:
        if st.button("🧹 Clear Battle Log", use_container_width=True):
            st.session_state.log = []

    if st.session_state.bj_deck is None or len(st.session_state.bj_player) == 0:
        st.info("Start a round to play Blackjack.")
        return

    p_total = blackjack_total(st.session_state.bj_player)
    d_total = blackjack_total(st.session_state.bj_dealer)

    # Show hands (dealer second card hidden if game not done)
    show_hand(st.session_state.bj_player, f"🧍 Your Hand — Total: {p_total}")

    if st.session_state.bj_done:
        show_hand(st.session_state.bj_dealer, f"🧑‍💼 Dealer Hand — Total: {d_total}")
    else:
        dealer_visible = [st.session_state.bj_dealer[0]]
        st.markdown("### 🧑‍💼 Dealer Hand — Total: ?")
        cols = st.columns(2)
        with cols[0]:
            st.markdown(card_html(dealer_visible[0]), unsafe_allow_html=True)
        with cols[1]:
            st.markdown(
                """
                <div style="
                    width:120px;height:170px;border-radius:18px;
                    border:2px dashed rgba(0,0,0,0.25);
                    display:flex;align-items:center;justify-content:center;
                    background:linear-gradient(180deg,#0ea5e9,#1d4ed8);
                    color:white;font-weight:800;box-shadow:0 10px 22px rgba(0,0,0,0.18);
                    font-family: ui-sans-serif, system-ui;">
                    HIDDEN
                </div>
                """,
                unsafe_allow_html=True
            )

    st.divider()

    # Player actions
    if not st.session_state.bj_done:
        a, b = st.columns(2)
        with a:
            if st.button("➕ Hit", use_container_width=True):
                st.session_state.bj_player.extend(st.session_state.bj_deck.deal(1))
                p_total = blackjack_total(st.session_state.bj_player)
                add_log("➕ Blackjack: You hit.")

                if p_total > 21:
                    st.session_state.bj_done = True
                    st.session_state.bj_message = "Bust! Dealer wins. 💀"
                    st.session_state.score_cpu += 1
                    add_log("💀 Blackjack: You bust. Dealer wins.")

        with b:
            if st.button("⛔ Stay", use_container_width=True):
                add_log("⛔ Blackjack: You stay.")
                finish_blackjack()

    # Message + scoreboard
    s1, s2, s3 = st.columns(3)
    with s1:
        st.metric("Player Wins", st.session_state.score_player)
    with s2:
        st.metric("CPU Wins", st.session_state.score_cpu)
    with s3:
        st.metric("Ties", st.session_state.score_ties)

    if st.session_state.bj_message:
        if "win" in st.session_state.bj_message.lower():
            st.success(st.session_state.bj_message)
        elif "dealer wins" in st.session_state.bj_message.lower() or "bust" in st.session_state.bj_message.lower():
            st.error(st.session_state.bj_message)
        else:
            st.info(st.session_state.bj_message)


# -----------------------------
# App Layout
# -----------------------------
st.set_page_config(page_title="Card Game Arcade", page_icon="🎴", layout="centered")
init_state()

st.title("🎴 Card Game Arcade")
st.caption("A mini-arcade built from your card/deck code — now with cards, buttons, scoring, and a battle log.")

with st.sidebar:
    st.header("🕹️ Choose a Mode")
    st.session_state.arcade_mode = st.radio(
        "Game Mode",
        ["Deal 5", "High Suit Battle", "Mini Blackjack (21)"],
        index=["Deal 5", "High Suit Battle", "Mini Blackjack (21)"].index(st.session_state.arcade_mode)
    )

    st.divider()
    if st.button("🔄 Reset Scores", use_container_width=True):
        st.session_state.score_player = 0
        st.session_state.score_cpu = 0
        st.session_state.score_ties = 0
        add_log("🔄 Scores reset.")

    if st.button("🧨 Full Reset (everything)", use_container_width=True):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()

# Render selected mode
if st.session_state.arcade_mode == "Deal 5":
    mode_deal_5()
elif st.session_state.arcade_mode == "High Suit Battle":
    mode_high_suit_battle()
else:
    mode_blackjack()

st.divider()

# Battle Log
st.subheader("📜 Game Log (latest first)")
if not st.session_state.log:
    st.write("No actions yet.")
else:
    for entry in st.session_state.log[:20]:
        st.write(entry)

with st.expander("📌 Rules & Notes"):
    st.write("**High Suit Battle:** Suit power decides winner (Spades 4, Hearts 3, Diamonds 2, Clubs 1).")
    st.write("**Blackjack:** Aces can count as 11 or 1 automatically if you would bust.")
    st.write("This app uses Streamlit session state so your game doesn’t reset every click.")
