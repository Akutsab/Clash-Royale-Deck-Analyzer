import streamlit as st

from api import get_player
from collector import collect_player_battles
from predictor import predict_top_decks
from duel_predictor import predict_duel_decks


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Clash Royale Deck Predictor",
    page_icon="⚔️",
    layout="wide"
)


# ==================================================
# PAGE HEADER
# ==================================================

st.title("⚔️ Clash Royale Deck Predictor")

st.write(
    "Analyze a player's battle history and estimate "
    "their most likely decks."
)


# ==================================================
# USER INPUT
# ==================================================

player_tag = st.text_input(
    "Enter Player Tag",
    placeholder="#R0LL28PVP"
)


prediction_mode = st.selectbox(
    "Select Prediction Mode",
    [
        "Path of Legends",
        "Friendly / Competitive",
        "Event",
        "Clan War"
    ]
)


CATEGORY_MAP = {
    "Path of Legends": "PATH_OF_LEGENDS",
    "Friendly / Competitive": "FRIENDLY",
    "Event": "EVENT"
}


# ==================================================
# HELPER: DISPLAY A DECK
# ==================================================

def display_deck(deck):

    if not deck:

        st.warning(
            "No card information is available "
            "for this deck."
        )

        return


    card_columns = st.columns(8)


    for column, card in zip(
        card_columns,
        deck
    ):

        with column:

            image_url = card.get(
                "image_url"
            )


            if image_url:

                st.image(
                    image_url,
                    use_container_width=True
                )


            st.caption(
                card.get(
                    "name",
                    "Unknown Card"
                )
            )


# ==================================================
# HELPER: DISPLAY CONFIDENCE
# ==================================================

def display_confidence(
    confidence,
    reason
):

    if confidence in [
        "INSUFFICIENT DATA",
        "VERY LOW",
        "LOW"
    ]:

        st.warning(
            reason
        )


    elif confidence == "MEDIUM":

        st.info(
            reason
        )


    else:

        st.success(
            reason
        )


# ==================================================
# HELPER: DISPLAY NORMAL DECK PREDICTIONS
# ==================================================

def display_normal_predictions(
    result,
    section_title,
    section_description,
    empty_message,
    deck_title="Deck Family"
):

    predictions = result.get(
        "predictions",
        []
    )


    st.subheader(
        section_title
    )


    st.caption(
        section_description
    )


    confidence = result.get(
        "confidence",
        "Unknown"
    )


    confidence_reason = result.get(
        "confidence_reason",
        (
            "No confidence information "
            "is available."
        )
    )


    display_confidence(
        confidence,
        confidence_reason
    )


    if not predictions:

        st.warning(
            empty_message
        )

        return


    for rank, prediction in enumerate(
        predictions,
        start=1
    ):

        family_probability = (
            prediction.get(
                "probability",
                0
            )
        )


        family_deck = (
            prediction.get(
                "deck",
                []
            )
        )


        family_usage = (
            prediction.get(
                "usage_count",
                0
            )
        )


        family_last_used = (
            prediction.get(
                "last_used",
                "Unknown"
            )
        )


        variants = (
            prediction.get(
                "variants",
                []
            )
        )


        variant_count = (
            prediction.get(
                "variant_count",
                len(variants)
            )
        )


        if (
            variant_count == 0
            and
            family_deck
        ):

            variant_count = 1


        st.markdown(
            f"## #{rank} {deck_title} — "
            f"{family_probability}%"
        )


        display_deck(
            family_deck
        )


        (
            info_col1,
            info_col2,
            info_col3
        ) = st.columns(3)


        info_col1.write(
            "📊 **Total Uses:** "
            f"{family_usage}"
        )


        info_col2.write(
            "🕒 **Last Used:** "
            f"{family_last_used}"
        )


        info_col3.write(
            "🃏 **Exact Variants:** "
            f"{variant_count}"
        )


        probability_value = max(
            0.0,
            min(
                family_probability / 100,
                1.0
            )
        )


        st.progress(
            probability_value
        )


        # ==============================================
        # EXACT DECK VARIANTS
        # ==============================================

        if (
            variant_count > 1
            and
            variants
        ):

            with st.expander(
                f"View {variant_count} "
                "exact deck variants"
            ):

                for (
                    variant_number,
                    variant
                ) in enumerate(
                    variants,
                    start=1
                ):

                    st.markdown(
                        "### Variant "
                        f"{variant_number}"
                    )


                    (
                        probability_col1,
                        probability_col2
                    ) = st.columns(2)


                    variant_probability = (
                        variant.get(
                            "probability",
                            0
                        )
                    )


                    overall_probability = (
                        variant.get(
                            "overall_probability",
                            0
                        )
                    )


                    probability_col1.metric(
                        "Probability Within Family",
                        f"{variant_probability}%"
                    )


                    probability_col2.metric(
                        "Overall Probability",
                        f"{overall_probability}%"
                    )


                    variant_deck = (
                        variant.get(
                            "deck",
                            []
                        )
                    )


                    display_deck(
                        variant_deck
                    )


                    (
                        variant_info_col1,
                        variant_info_col2
                    ) = st.columns(2)


                    variant_usage = (
                        variant.get(
                            "usage_count",
                            0
                        )
                    )


                    variant_last_used = (
                        variant.get(
                            "last_used",
                            "Unknown"
                        )
                    )


                    variant_info_col1.write(
                        "📊 **Used:** "
                        f"{variant_usage} time(s)"
                    )


                    variant_info_col2.write(
                        "🕒 **Last Used:** "
                        f"{variant_last_used}"
                    )


                    if (
                        variant_number
                        <
                        len(variants)
                    ):

                        st.divider()


        else:

            st.caption(
                "This family currently contains "
                "one exact deck variant."
            )


        st.divider()


    # ==============================================
    # PREDICTION COVERAGE
    # ==============================================

    st.markdown(
        "### 📈 Prediction Coverage"
    )


    (
        coverage_col1,
        coverage_col2
    ) = st.columns(2)


    top_coverage = result.get(
        "top_four_coverage",
        0
    )


    other_probability = result.get(
        "other_probability",
        0
    )


    coverage_col1.metric(
        "Top Deck Families",
        f"{top_coverage}%"
    )


    coverage_col2.metric(
        "Other Deck Families",
        f"{other_probability}%"
    )


# ==================================================
# HELPER: DISPLAY DUEL PREDICTIONS
# ==================================================

def display_duel_predictions(
    duel_result
):

    st.subheader(
        "🛡️ Clan War Duel Deck Sets"
    )


    st.info(
        "These decks are used together during one "
        "Clan War Duel. A Duel that ends 2–0 reveals "
        "two decks because the third round is not "
        "played. A Duel that ends 2–1 reveals all "
        "three played decks."
    )


    duel_confidence = duel_result.get(
        "confidence",
        "Unknown"
    )


    duel_confidence_reason = duel_result.get(
        "confidence_reason",
        (
            "No Duel confidence information "
            "is available."
        )
    )


    display_confidence(
        duel_confidence,
        duel_confidence_reason
    )


    possible_sets = duel_result.get(
        "possible_sets",
        []
    )


    if not possible_sets:

        st.warning(
            "No Duel deck prediction could be "
            "created from this player's stored "
            "Duel history."
        )


        st.write(
            "At least two compatible Duel decks "
            "are required. The player's recent "
            "battle history may not contain a "
            "Clan War Duel."
        )

        return


    for duel_set in possible_sets:

        set_number = duel_set.get(
            "set_number",
            1
        )


        set_probability = duel_set.get(
            "probability",
            0
        )


        duel_decks = duel_set.get(
            "decks",
            []
        )


        deck_count = duel_set.get(
            "deck_count",
            len(duel_decks)
        )


        is_complete = duel_set.get(
            "is_complete",
            deck_count == 3
        )


        unrevealed_count = (
            duel_set.get(
                "unrevealed_deck_count",
                max(
                    0,
                    3 - deck_count
                )
            )
        )


        st.markdown(
            "## Possible Duel Set "
            f"#{set_number}"
        )


        (
            set_col1,
            set_col2
        ) = st.columns(2)


        set_col1.metric(
            "Relative Set Probability",
            f"{set_probability}%"
        )


        set_col2.metric(
            "Revealed Decks in Set",
            deck_count
        )


        progress_value = max(
            0.0,
            min(
                set_probability / 100,
                1.0
            )
        )


        st.progress(
            progress_value
        )


        st.caption(
            "This percentage is relative to the "
            "candidate Duel sets displayed. It is "
            "not an absolute guarantee."
        )


        if (
            not is_complete
            and
            deck_count == 2
        ):

            st.info(
                "Only two Duel decks were revealed. "
                "The Duel ended after two rounds, so "
                "the player's third deck was not "
                "played and remains unknown."
            )


        elif unrevealed_count > 0:

            st.info(
                f"{unrevealed_count} Duel deck(s) "
                "were not revealed in the available "
                "match history."
            )


        for deck_prediction in duel_decks:

            deck_position = (
                deck_prediction.get(
                    "position",
                    1
                )
            )


            st.markdown(
                "### 🃏 Duel Deck "
                f"{deck_position}"
            )


            duel_deck = (
                deck_prediction.get(
                    "deck",
                    []
                )
            )


            display_deck(
                duel_deck
            )


            (
                deck_info_col1,
                deck_info_col2,
                deck_info_col3
            ) = st.columns(3)


            usage_count = (
                deck_prediction.get(
                    "usage_count",
                    0
                )
            )


            last_used = (
                deck_prediction.get(
                    "last_used",
                    "Unknown"
                )
            )


            variant_count = (
                deck_prediction.get(
                    "variant_count",
                    1
                )
            )


            deck_info_col1.write(
                "📊 **Used:** "
                f"{usage_count} time(s)"
            )


            deck_info_col2.write(
                "🕒 **Last Used:** "
                f"{last_used}"
            )


            deck_info_col3.write(
                "🃏 **Exact Variants:** "
                f"{variant_count}"
            )


            variants = (
                deck_prediction.get(
                    "variants",
                    []
                )
            )


            if len(variants) > 1:

                with st.expander(
                    f"View {len(variants)} "
                    "exact deck variants"
                ):

                    for (
                        variant_number,
                        variant
                    ) in enumerate(
                        variants,
                        start=1
                    ):

                        st.markdown(
                            "#### Variant "
                            f"{variant_number}"
                        )


                        variant_probability = (
                            variant.get(
                                "probability",
                                0
                            )
                        )


                        st.metric(
                            "Probability Within Family",
                            f"{variant_probability}%"
                        )


                        variant_deck = (
                            variant.get(
                                "deck",
                                []
                            )
                        )


                        display_deck(
                            variant_deck
                        )


                        (
                            variant_col1,
                            variant_col2
                        ) = st.columns(2)


                        variant_usage = (
                            variant.get(
                                "usage_count",
                                0
                            )
                        )


                        variant_last_used = (
                            variant.get(
                                "last_used",
                                "Unknown"
                            )
                        )


                        variant_col1.write(
                            "📊 **Used:** "
                            f"{variant_usage} time(s)"
                        )


                        variant_col2.write(
                            "🕒 **Last Used:** "
                            f"{variant_last_used}"
                        )


                        if (
                            variant_number
                            <
                            len(variants)
                        ):

                            st.divider()


            st.divider()


        if (
            not is_complete
            and
            deck_count == 2
        ):

            st.markdown(
                "### ❔ Duel Deck 3"
            )


            st.warning(
                "Not revealed — the Duel ended "
                "2–0, so the third round was not "
                "played."
            )


        if (
            set_number
            <
            len(possible_sets)
        ):

            st.markdown(
                "---"
            )


# ==================================================
# ANALYZE BUTTON
# ==================================================

analyze_button = st.button(
    "Analyze Player",
    type="primary",
    use_container_width=True
)


# ==================================================
# RUN ANALYSIS
# ==================================================

if analyze_button:

    if not player_tag.strip():

        st.warning(
            "Please enter a player tag."
        )


    else:

        try:

            # ==========================================
            # FETCH PLAYER AND COLLECT BATTLES
            # ==========================================

            with st.spinner(
                "Collecting and analyzing "
                "recent battles..."
            ):

                player = get_player(
                    player_tag
                )


                collection_result = (
                    collect_player_battles(
                        player_tag
                    )
                )


                is_clan_war_mode = (
                    prediction_mode
                    ==
                    "Clan War"
                )


                if is_clan_war_mode:

                    duel_result = (
                        predict_duel_decks(
                            player_tag
                        )
                    )


                    war_result = (
                        predict_top_decks(
                            player_tag,
                            "WAR"
                        )
                    )


                else:

                    category = (
                        CATEGORY_MAP[
                            prediction_mode
                        ]
                    )


                    result = (
                        predict_top_decks(
                            player_tag,
                            category
                        )
                    )


            st.success(
                "Analysis completed!"
            )


            # ==========================================
            # PLAYER PROFILE
            # ==========================================

            player_name = player.get(
                "name",
                "Unknown Player"
            )


            displayed_player_tag = player.get(
                "tag",
                player_tag
            )


            trophies = player.get(
                "trophies",
                "Unknown"
            )


            st.subheader(
                f"👤 {player_name}"
            )


            st.caption(
                f"Player Tag: {displayed_player_tag}"
            )


            # ==========================================
            # CLAN WAR METRICS
            # ==========================================

            if is_clan_war_mode:

                total_duels = (
                    duel_result.get(
                        "total_duels",
                        0
                    )
                )


                total_war_battles = (
                    war_result.get(
                        "total_battles",
                        0
                    )
                )


                total_round_decks = (
                    duel_result.get(
                        "total_round_decks",
                        0
                    )
                )


                deck_family_count = (
                    duel_result.get(
                        "deck_family_count",
                        0
                    )
                )


                (
                    profile_col1,
                    profile_col2,
                    profile_col3
                ) = st.columns(3)


                profile_col1.metric(
                    "Trophies",
                    trophies
                )


                profile_col2.metric(
                    "Duel Matches",
                    total_duels
                )


                profile_col3.metric(
                    "War 1v1 Battles",
                    total_war_battles
                )


                (
                    clan_col1,
                    clan_col2
                ) = st.columns(2)


                clan_col1.metric(
                    "Duel Round Decks",
                    total_round_decks
                )


                clan_col2.metric(
                    "Duel Deck Families",
                    deck_family_count
                )


            # ==========================================
            # NORMAL MODE METRICS
            # ==========================================

            else:

                (
                    profile_col1,
                    profile_col2,
                    profile_col3
                ) = st.columns(3)


                total_battles = result.get(
                    "total_battles",
                    0
                )


                confidence = result.get(
                    "confidence",
                    "Unknown"
                )


                profile_col1.metric(
                    "Trophies",
                    trophies
                )


                profile_col2.metric(
                    "Relevant Battles Analyzed",
                    total_battles
                )


                profile_col3.metric(
                    "Prediction Confidence",
                    confidence
                )


                confidence_reason = (
                    result.get(
                        "confidence_reason",
                        (
                            "No confidence information "
                            "is available."
                        )
                    )
                )


                display_confidence(
                    confidence,
                    confidence_reason
                )


            # ==========================================
            # BATTLE COLLECTION DETAILS
            # ==========================================

            with st.expander(
                "📁 Battle Collection Details"
            ):

                (
                    detail_col1,
                    detail_col2,
                    detail_col3
                ) = st.columns(3)


                battles_received = (
                    collection_result.get(
                        "received",
                        0
                    )
                )


                new_battles = (
                    collection_result.get(
                        "new",
                        0
                    )
                )


                duplicates_skipped = (
                    collection_result.get(
                        "duplicates",
                        0
                    )
                )


                detail_col1.metric(
                    "Battles Received",
                    battles_received
                )


                detail_col2.metric(
                    "New Battles Stored",
                    new_battles
                )


                detail_col3.metric(
                    "Duplicates Skipped",
                    duplicates_skipped
                )


                if is_clan_war_mode:

                    duel_rounds_stored = (
                        collection_result.get(
                            "duel_rounds_stored",
                            0
                        )
                    )


                    st.write(
                        "New Duel round decks stored: "
                        f"**{duel_rounds_stored}**"
                    )


            # ==================================================
            # CLAN WAR PAGE
            # ==================================================

            if is_clan_war_mode:

                st.header(
                    "⚔️ Clan War Analysis"
                )


                st.info(
                    "Clan War uses two deck formats. "
                    "The Duel decks are used together "
                    "during one Duel battle, while the "
                    "War 1v1 decks are used individually "
                    "in separate battles."
                )


                # ======================================
                # DUEL SECTION
                # ======================================

                display_duel_predictions(
                    duel_result
                )


                st.markdown(
                    "---"
                )


                # ======================================
                # WAR 1V1 SECTION
                # ======================================

                display_normal_predictions(
                    result=war_result,
                    section_title=(
                        "⚔️ Clan War 1v1 "
                        "Deck Predictions"
                    ),
                    section_description=(
                        "These decks are used "
                        "individually in regular "
                        "Clan War 1v1 battles. "
                        "Only one deck is used in "
                        "each battle."
                    ),
                    empty_message=(
                        "No stored Clan War 1v1 "
                        "battles were found for "
                        "this player."
                    ),
                    deck_title="War 1v1 Deck"
                )


            # ==================================================
            # NORMAL MODE PAGE
            # ==================================================

            else:

                display_normal_predictions(
                    result=result,
                    section_title=(
                        "🎯 Top Deck-Family "
                        "Predictions"
                    ),
                    section_description=(
                        "Decks sharing at least "
                        "7 of their 8 cards are "
                        "grouped into one family."
                    ),
                    empty_message=(
                        "No stored battles were "
                        f"found for {prediction_mode}."
                    ),
                    deck_title="Deck Family"
                )


        # ==============================================
        # ERROR HANDLING
        # ==============================================

        except Exception as error:

            st.error(
                "Unable to analyze this player."
            )


            st.exception(
                error
            )