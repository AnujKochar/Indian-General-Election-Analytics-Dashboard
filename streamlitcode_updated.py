import streamlit as st
import pandas as pd
import sqlite3
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import os

#  PAGE CONFIG 
st.set_page_config(
    page_title="India Election 2024 Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("Indian General Election Analytics Dashboard")
st.caption("Interactive Data Analytics & Visualization (Lok Sabha Election)")

#  LOAD DATA 
@st.cache_data
def load_data():
    # Database check
    if os.path.exists("election_db.sqlite"):
        conn = sqlite3.connect("election_db.sqlite")
        df = pd.read_sql("SELECT * FROM election_results", conn)
        conn.close()
        return df
    else:
        # Agar DB nahi hai to CSV load karega
        st.warning("Database not found! Loading from CSV...")
        df = pd.read_csv("cleaned_election_data.csv")
        return df

df = load_data()

# SIDEBAR \
st.sidebar.header("🔍 Filters")
selected_state = st.sidebar.selectbox(
    "Select State",
    sorted(df["State"].unique())
)

state_data = df[df["State"] == selected_state]

#  KPI METRICS 
# Column name safety check (Is_Winner vs Is_winner)
winner_col = 'Is_Winner' if 'Is_Winner' in state_data.columns else 'Is_winner'

total_votes = int(state_data["Total Votes"].sum())
total_constituencies = state_data["Constituency"].nunique()
total_winners = state_data[state_data[winner_col] == 1].shape[0]

# Top party calculation
top_party_name = (
    state_data.groupby("Party")["Total Votes"]
    .sum()
    .sort_values(ascending=False)
    .index[0]
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Votes", f"{total_votes:,}")
col2.metric("Constituencies", total_constituencies)
col3.metric("Leading Party", top_party_name)
col4.metric("Winners Declared", total_winners)

st.divider()

#  TABS FOR SECTIONS 
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Data Overview", 
    "📈 Party Analysis (Top 5)", 
    "🏆 Winners ", 
    "🤖 ML Prediction"
])

#  TAB 1: DATA OVERVIEW 
with tab1:
    st.subheader(f"ALL Data for {selected_state}")
    st.dataframe(state_data, use_container_width=True)

#  TAB 2: PARTY ANALYSIS (MODIFIED) 
with tab2:
    st.subheader("Top 5 Parties Performance")
    
    col_graph1, col_graph2 = st.columns(2)

    # --- CHANGE 1: Sirf Top 5 Parties select ki hain ---
    party_votes = state_data.groupby('Party')['Total Votes'].sum().sort_values(ascending=False).head(5)
    
    with col_graph1:
        st.markdown("**Votes per Party (Top 5)**")
        fig, ax = plt.subplots()
        sns.barplot(x=party_votes.values, y=party_votes.index, ax=ax, palette="viridis")
        ax.set_xlabel("Total Votes")
        st.pyplot(fig)

    with col_graph2:
        st.markdown("**Vote Share Distribution (Top 5)**")
        fig2, ax2 = plt.subplots(figsize=(7,7))
        ax2.pie(
            party_votes.values, 
            labels=party_votes.index,
            autopct='%1.1f%%', 
            startangle=140,
            pctdistance=0.75,
            labeldistance=1.25,
            radius=1.3,
            colors=sns.color_palette("pastel")
        )
        ax2.axis('equal')
        st.pyplot(fig2)
    #  SEAT COUNT ANALYSIS 
    st.markdown("### 🏆 Seats Won by Party (Top 5)")

    # Filter only winners
    seat_count = state_data[state_data[winner_col] == 1]["Party"].value_counts()

    #  GRAPH 
    fig3, ax3 = plt.subplots(figsize=(4, 3))  # smaller size

    sns.barplot(
        x=seat_count.values, 
        y=seat_count.index, 
        ax=ax3, 
        palette="coolwarm"
    )

    ax3.set_xlabel("Number of Seats Won")
    ax3.set_ylabel("Party")
    ax3.set_title(" Seats Won Parties by")

    st.pyplot(fig3)

    # TABLE (NOW BELOW GRAPH) 
    st.markdown("#### 📋 Seat Count Table")

    seat_df = seat_count.reset_index()
    seat_df.columns = ["Party", "Seats Won"]

    st.dataframe(seat_df, use_container_width=True)
    
#  TAB 3: WINNERS (MODIFIED) 
with tab3:
    st.subheader("🏆 Constituency Winners ")
    
    # Winners filter logic
    winners = state_data[state_data[winner_col] == 1][
        ["Constituency", "Candidate", "Party", "Total Votes", "Victory Margin"]
    ]
    
    #  CHANGE 2: Sorted by Constituency Name (A to Z) ---
    winners = winners.sort_values("Constituency", ascending=True)

    st.dataframe(winners, use_container_width=True)

    # Close Contests logic (Isme Margin wise hi better rehta hai, isliye same rakha hai)
    st.markdown("### ⚔️ Close Contests (Margin < 20,000)")
    close_fights = winners[winners["Victory Margin"] < 20000].sort_values("Victory Margin")

    if close_fights.empty:
        st.success("No close contests found in this state.")
    else:
        st.dataframe(close_fights, use_container_width=True)

#  TAB 4: ML PREDICTION 
with tab4:
    st.subheader("🔮 Vote Prediction (Machine Learning)")

    st.write(
        "This model predicts **Total Votes** based on expected "
        "**EVM votes** and **Postal votes**."
    )

    evm_votes = st.number_input(
        "Enter Expected EVM Votes",
        min_value=0,
        value=10000
    )

    postal_votes = st.number_input(
        "Enter Expected Postal Votes",
        min_value=0,
        value=500
    )

    if st.button("Predict Total Votes"):
        # Model path check
        model_filename = "vote_predict_model.pkl" # Check agar aapne naam change kiya ho
        
        if os.path.exists(model_filename):
            try:
                model = joblib.load(model_filename)
                prediction = model.predict([[evm_votes, postal_votes]])
                st.success(f"✅ Predicted Total Votes: **{int(prediction[0]):,}**")
            except Exception as e:
                st.error(f"Error loading model: {e}")
        else:
            st.error("⚠️ Model file not found! Please run 'model_training.py' first.")