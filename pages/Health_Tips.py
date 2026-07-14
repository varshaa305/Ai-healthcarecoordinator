import random
import streamlit as st

from utils.helper import page_header, show_success


def render_health_tips() -> None:
    page_header("Health & Wellness Coordinator", "Explore daily clinical guidance and log active wellness habits.")

    # Structured database of health tips
    tips_db = {
        "Nutrition & Diet 🍎": [
            "Prioritize whole grains, leafy greens, and lean proteins in meals.",
            "Limit intake of ultra-processed sugars and high-sodium foods to support blood pressure.",
            "Eat smaller, more frequent meals to maintain steady blood glucose levels.",
            "Incorporate prebiotic foods (like garlic, onions, bananas) to support gut health.",
            "Try to eat a rainbow of vegetables throughout the week to cover various vitamins."
        ],
        "Exercise & Mobility 🏃": [
            "Aim for at least 150 minutes of moderate-intensity aerobic exercise every week.",
            "Incorporate strength training activities at least twice a week for joint health.",
            "Stand up and stretch for 5 minutes for every hour spent sitting at a desk.",
            "A simple 15-minute brisk walk after lunch can improve digestion and reduce insulin spikes.",
            "Support flexibility by doing gentle yoga or static stretches before sleeping."
        ],
        "Hydration & Water 💧": [
            "Aim for 8-10 glasses of water daily to support digestion and kidney function.",
            "Keep a reusable water bottle on your desk as a physical reminder to sip water.",
            "Drink a glass of water immediately after waking up to kickstart metabolism.",
            "Substituted sugary sodas with sparkling water infused with fresh lemon or cucumber.",
            "Your body can mistake dehydration for hunger. Drink water if you feel snacky."
        ],
        "Sleep & Recovery 💤": [
            "Maintain a consistent sleep schedule by waking up and sleeping at the same time.",
            "Ensure your bedroom is dark, quiet, and cool (around 65-68°F) for optimal sleep.",
            "Turn off screens (phones, TVs, tablets) at least 1 hour before bedtime to support melatonin.",
            "Avoid heavy meals, caffeine, and alcohol close to bedtime to prevent sleep disruptions.",
            "Practice deep breathing exercises for 5 minutes if you struggle to fall asleep."
        ],
        "Mental Health & Focus 🧠": [
            "Dedicate 5-10 minutes each morning to quiet mindfulness, meditation, or breathing.",
            "Practice saying 'no' to over-commitments to prevent clinical burnout.",
            "Take short outdoor breaks to look at natural greenery; it reduces cortisol levels.",
            "Connect with a friend or colleague today for a meaningful social chat.",
            "Write down 3 things you are grateful for each evening to foster positivity."
        ]
    }

    left_col, right_col = st.columns([3, 2])

    with left_col:
        st.subheader("💡 Today's Health Highlight")
        
        # Category Selector
        selected_category = st.selectbox(
            "Filter Tips by Category", 
            ["Randomized Mix"] + list(tips_db.keys())
        )
        
        # Determine tip to display
        if "selected_tip" not in st.session_state or st.button("🔄 Rotate/Get Next Tip"):
            if selected_category == "Randomized Mix":
                cat = random.choice(list(tips_db.keys()))
                tip = random.choice(tips_db[cat])
                st.session_state["selected_tip"] = (cat, tip)
            else:
                tip = random.choice(tips_db[selected_category])
                st.session_state["selected_tip"] = (selected_category, tip)
        elif selected_category != "Randomized Mix":
            # If category changed, force select a tip from that category
            cat_in_state = st.session_state["selected_tip"][0]
            if cat_in_state != selected_category:
                tip = random.choice(tips_db[selected_category])
                st.session_state["selected_tip"] = (selected_category, tip)

        current_cat, current_tip = st.session_state["selected_tip"]
        
        # Color codes based on category
        theme_colors = {
            "Nutrition & Diet 🍎": ("#fef3c7", "#f59e0b", "#78350f"),
            "Exercise & Mobility 🏃": ("#ecfdf5", "#10b981", "#064e3b"),
            "Hydration & Water 💧": ("#eff6ff", "#2563eb", "#1e3a8a"),
            "Sleep & Recovery 💤": ("#f5f3ff", "#8b5cf6", "#4c1d95"),
            "Mental Health & Focus 🧠": ("#fdf2f8", "#ec4899", "#701a75")
        }
        
        bg_col, border_col, text_col = theme_colors.get(current_cat, ("#f3f4f6", "#9ca3af", "#1f2937"))
        
        st.markdown(
            f"""
            <div style="background-color: {bg_col}; border: 1px solid {bg_col}; border-left: 6px solid {border_col}; border-radius: 12px; padding: 1.5rem; margin-top: 1rem; margin-bottom: 2rem;">
                <span style="font-size: 0.8rem; text-transform: uppercase; font-weight: bold; color: {border_col}; letter-spacing: 0.05em;">{current_cat}</span>
                <p style="margin: 0.5rem 0 0 0; font-size: 1.15rem; font-weight: 600; color: {text_col}; line-height: 1.5;">"{current_tip}"</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.caption("Wellness tips are updated on page refresh or category rotation.")

    with right_col:
        st.subheader("✅ Daily Healthy Habits Tracker")
        st.write("Track and build small healthy habits throughout the day.")
        
        # Logged achievements inside session
        if "wellness_habits" not in st.session_state:
            st.session_state["wellness_habits"] = {
                "water": False,
                "sleep": False,
                "walk": False,
                "mindful": False,
                "diet": False
            }
            
        habits = st.session_state["wellness_habits"]
        
        h_water = st.checkbox("Drank 8+ glasses of water 💧", value=habits["water"])
        h_sleep = st.checkbox("Slept 7-8 hours last night 💤", value=habits["sleep"])
        h_walk = st.checkbox("Completed 30 minutes of physical activity 🏃", value=habits["walk"])
        h_mindful = st.checkbox("Took a 5-minute stress/breathing break 🧠", value=habits["mindful"])
        h_diet = st.checkbox("Ate 3 servings of vegetables/fruits 🥗", value=habits["diet"])
        
        # Save state changes
        if (h_water != habits["water"] or h_sleep != habits["sleep"] or 
            h_walk != habits["walk"] or h_mindful != habits["mindful"] or h_diet != habits["diet"]):
            st.session_state["wellness_habits"] = {
                "water": h_water,
                "sleep": h_sleep,
                "walk": h_walk,
                "mindful": h_mindful,
                "diet": h_diet
            }
            st.rerun()

        # Score calculation
        checked_list = [h_water, h_sleep, h_walk, h_mindful, h_diet]
        checked_count = sum(checked_list)
        total_habits = len(checked_list)
        
        st.markdown("---")
        st.write("**Today's Wellness Index:**")
        score = checked_count / total_habits
        st.progress(score)
        
        st.write(f"Completed **{checked_count} of {total_habits}** habits.")
        if checked_count == total_habits:
            show_success("Perfect score! Keep up this amazing lifestyle pace!")
