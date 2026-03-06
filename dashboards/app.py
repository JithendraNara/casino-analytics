"""Streamlit dashboard for Casino Analytics."""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
from src.schemas.models import Player, PlayerActivity, ChurnScore
from src.utils.config import settings

# Configure page
st.set_page_config(
    page_title="Casino Analytics Platform",
    page_icon="🎰",
    layout="wide"
)

# Database connection
engine = create_engine(settings.database_url)


def load_data():
    """Load data from database."""
    with engine.connect() as conn:
        players = pd.read_sql("SELECT * FROM players", conn)
        activities = pd.read_sql("SELECT * FROM player_activities", conn)
        churn = pd.read_sql("SELECT * FROM churn_scores", conn)
    return players, activities, churn


def main():
    """Main dashboard."""
    st.title("🎰 Casino Player Analytics Platform")
    st.markdown("### Behavioral Analytics & Churn Prediction")

    # Sidebar
    st.sidebar.header("Navigation")
    page = st.sidebar.radio(
        "Go to",
        ["Overview", "Player Insights", "Betting Analysis", "Churn Prediction", "Tableau Export"]
    )

    with st.spinner("Loading data..."):
        players, activities, churn = load_data()

    if page == "Overview":
        overview_page(players, activities, churn)
    elif page == "Player Insights":
        player_insights_page(players, activities)
    elif page == "Betting Analysis":
        betting_analysis_page(activities)
    elif page == "Churn Prediction":
        churn_page(churn, players)
    else:
        tableau_export_page(players, activities, churn)


def overview_page(players, activities, churn):
    """Overview dashboard."""
    st.header("📊 Platform Overview")

    # KPI metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Players", len(players))
    with col2:
        st.metric("Total Activities", len(activities))
    with col3:
        st.metric("Total Bet Amount", f"${activities['bet_amount'].sum():,.0f}")
    with col4:
        st.metric("High Risk Players", len(churn[churn["risk_level"].isin(["HIGH", "CRITICAL"])]))

    # Charts
    col1, col2 = st.columns(2)

    with col1:
        # Active players over time
        activities["date"] = pd.to_datetime(activities["timestamp"]).dt.date
        daily_active = activities.groupby("date")["player_id"].nunique().reset_index()
        fig = px.line(
            daily_active,
            x="date",
            y="player_id",
            title="Daily Active Players"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # VIP distribution
        vip_dist = players["vip_level"].value_counts()
        fig = px.pie(
            values=vip_dist.values,
            names=vip_dist.index,
            title="Player VIP Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)


def player_insights_page(players, activities):
    """Player insights page."""
    st.header("👥 Player Insights")

    col1, col2 = st.columns(2)

    with col1:
        # Country distribution
        country_dist = players["country"].value_counts().head(10)
        fig = px.bar(
            x=country_dist.index,
            y=country_dist.values,
            title="Top 10 Countries",
            labels={"x": "Country", "y": "Players"}
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Age distribution
        fig = px.histogram(
            players,
            x="age",
            nbins=20,
            title="Player Age Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    # Session duration analysis
    st.subheader("Session Duration")
    fig = px.histogram(
        activities,
        x="session_duration",
        nbins=30,
        title="Session Duration Distribution",
        labels={"session_duration": "Duration (seconds)"}
    )
    st.plotly_chart(fig, use_container_width=True)


def betting_analysis_page(activities):
    """Betting analysis page."""
    st.header("🎲 Betting Analysis")

    # Game type performance
    game_stats = activities.groupby("game_type").agg({
        "bet_amount": ["sum", "mean", "count"],
        "win_amount": "sum",
        "net_amount": "sum"
    }).reset_index()
    game_stats.columns = ["game_type", "total_bet", "avg_bet", "sessions", "total_win", "net"]

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            game_stats,
            x="game_type",
            y="total_bet",
            title="Total Bet by Game Type",
            labels={"total_bet": "Total Bet Amount"}
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            game_stats,
            x="game_type",
            y="net",
            title="Net Revenue by Game Type",
            labels={"net": "Net Amount"}
        )
        st.plotly_chart(fig, use_container_width=True)

    # Device distribution
    st.subheader("Device Distribution")
    device_stats = activities.groupby("device_type").agg({
        "activity_id": "count",
        "bet_amount": "sum"
    }).reset_index()
    fig = px.pie(
        device_stats,
        values="activity_id",
        names="device_type",
        title="Sessions by Device Type"
    )
    st.plotly_chart(fig, use_container_width=True)


def churn_page(churn, players):
    """Churn prediction page."""
    st.header("⚠️ Churn Prediction")

    # Risk distribution
    col1, col2 = st.columns(2)

    with col1:
        risk_dist = churn["risk_level"].value_counts()
        fig = px.pie(
            values=risk_dist.values,
            names=risk_dist.index,
            title="Churn Risk Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # High risk players table
        high_risk = churn[churn["risk_level"].isin(["HIGH", "CRITICAL"])].head(20)
        st.dataframe(high_risk, use_container_width=True)

    # Churn factors
    st.subheader("Days Since Last Active")
    fig = px.histogram(
        churn,
        x="days_since_last_active",
        nbins=30,
        title="Days Since Last Activity"
    )
    st.plotly_chart(fig, use_container_width=True)


def tableau_export_page(players, activities, churn):
    """Tableau export page."""
    st.header("📤 Tableau Export")

    st.info("Export data for Tableau dashboards")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Players", len(players))
        csv = players.to_csv(index=False)
        st.download_button(
            "Download Player Data",
            csv,
            "players.csv",
            "text/csv"
        )

    with col2:
        st.metric("Activities", len(activities))
        csv = activities.to_csv(index=False)
        st.download_button(
            "Download Activity Data",
            csv,
            "activities.csv",
            "text/csv"
        )

    with col3:
        st.metric("Churn Scores", len(churn))
        csv = churn.to_csv(index=False)
        st.download_button(
            "Download Churn Data",
            csv,
            "churn.csv",
            "text/csv"
        )


if __name__ == "__main__":
    main()
