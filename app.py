
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Voting System", page_icon="🗳️")

# INITIALIZE DATA
for key, value in {
    "login": False,
    "voters": {},
    "candidates": [],
    "votes": {}
}.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ADMIN LOGIN
if not st.session_state.login:
    st.title("🗳️ Voting System")
    password = st.text_input("Admin Password", type="password")

    if st.button("Login"):
        if password == "admin123":
            st.session_state.login = True
            st.rerun()
        else:
            st.error("Wrong password!")

    st.stop()

st.title("🗳️ Voting System")

if st.button("Logout"):
    st.session_state.login = False
    st.rerun()

# TABS
voter_tab, candidate_tab, voting_tab, result_tab = st.tabs([
    "Voters", "Candidates", "Voting", "Results"
])

# VOTER REGISTRATION
with voter_tab:
    st.header("Voter Registration")

    vid = st.text_input("Voter ID").strip().upper()

    if st.button("Register Voter"):
        if not vid:
            st.warning("Enter a Voter ID!")
        elif vid in st.session_state.voters:
            st.error("Voter ID already exists!")
        else:
            st.session_state.voters[vid] = {"voted": []}
            st.success("Voter registered!")

    st.subheader("Registered Voters")

    if st.session_state.voters:
        data = [
            {
                "Voter ID": vid,
                "Positions Voted": len(info["voted"])
            }
            for vid, info in st.session_state.voters.items()
        ]
        st.dataframe(pd.DataFrame(data), hide_index=True)
    else:
        st.info("No registered voters yet.")

# CANDIDATE REGISTRATION
with candidate_tab:
    st.header("Candidate Registration")

    name = st.text_input("Candidate Name")
    party = st.text_input("Party / Group")

    position = st.selectbox("Position", [
        "President", "Vice President", "Secretary", "Treasurer"
    ], key="candidate_position")

    if st.button("Register Candidate"):
        names = [
            c["name"].casefold()
            for c in st.session_state.candidates
        ]

        duplicate_party = any(
            c["party"].casefold() == party.strip().casefold()
            and c["position"] == position
            for c in st.session_state.candidates
        )

        if not name.strip() or not party.strip():
            st.warning("Fill in all fields!")
        elif name.strip().casefold() in names:
            st.error("Candidate name already exists!")
        elif duplicate_party:
            st.error("Party already has a candidate for this position!")
        else:
            st.session_state.candidates.append({
                "name": name.strip(),
                "party": party.strip(),
                "position": position
            })

            st.session_state.votes[name.strip()] = 0
            st.success("Candidate registered!")

    st.subheader("Registered Candidates")

    if st.session_state.candidates:
        data = [
            {
                "Candidate": c["name"],
                "Party / Group": c["party"],
                "Position": c["position"]
            }
            for c in st.session_state.candidates
        ]
        st.dataframe(pd.DataFrame(data), hide_index=True)
    else:
        st.info("No candidates registered yet.")

# VOTING
with voting_tab:
    st.header("Cast Your Vote")

    if st.session_state.voters and st.session_state.candidates:

        vid = st.text_input("Enter Voter ID")

        positions = sorted(set(
            c["position"] for c in st.session_state.candidates
        ))

        pos = st.selectbox(
            "Select Position",
            positions,
            key="voting_position"
        )

        choices = [
            c["name"] for c in st.session_state.candidates
            if c["position"] == pos
        ]

        candidate = st.selectbox(
            "Choose Candidate",
            choices,
            key="voting_candidate"
        )

        if st.button("Submit Vote"):
            vid = vid.strip().upper()

            if vid not in st.session_state.voters:
                st.error("Voter not registered!")
            elif pos in st.session_state.voters[vid]["voted"]:
                st.error("You already voted for this position!")
            else:
                st.session_state.votes[candidate] += 1
                st.session_state.voters[vid]["voted"].append(pos)
                st.success("Vote submitted!")

    else:
        st.warning("Register voters and candidates first.")

# ELECTION RESULTS
with result_tab:
    st.header("Election Results")

    if st.session_state.candidates:

        positions = sorted(set(
            c["position"] for c in st.session_state.candidates
        ))

        pos = st.selectbox(
            "Select Position",
            positions,
            key="result_position"
        )

        data = [
            {
                "Candidate": c["name"],
                "Party": c["party"],
                "Votes": st.session_state.votes[c["name"]]
            }
            for c in st.session_state.candidates
            if c["position"] == pos
        ]

        df = pd.DataFrame(data)

        st.subheader("Results Table")
        st.dataframe(df, hide_index=True)

        st.subheader("📊 Voting Results Bar Graph")
        st.bar_chart(df.set_index("Candidate")["Votes"])

        st.metric("Total Votes", sum(st.session_state.votes.values()))
        st.metric("Total Candidates", len(st.session_state.candidates))

    else:
        st.info("No candidates registered yet.")

    # RESET VOTES
    if st.button("Reset All Votes"):
        for name in st.session_state.votes:
            st.session_state.votes[name] = 0

        for voter in st.session_state.voters.values():
            voter["voted"] = []

        st.success("Votes reset!")
        st.rerun()
