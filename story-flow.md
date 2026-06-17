# ARG Story Flowchart

This flowchart shows all nodes and their connections.

**Legend:**
- **Solid arrows** → Regular choices
- **Dashed arrows** → Auto-progression
- **Red dashed** → Catch-all (*)
- **Blue outline** → Conditional (requires token)
- **Green fill** → Has auto-rules
- **Yellow** → Starting node
- **Red** → Final choice node

```mermaid
graph TD
    Anger_Soldiers["Anger-Soldiers"] -->|prepare| Prepare
    Approach_Soldiers["Approach-Soldiers"] -->|convince-soldiers| Convince_Soldiers
    Armoured1 -->|armoured2| Armoured2
    Armoured1 -->|landing-choice| Landing_Choice
    Armoured2 -->|landing-choice| Landing_Choice
    Armoured_Ship -->|armoured1| Armoured1

    Attempt_Fix -->|call-cogs| Call_Cogs
    Attempt_Fix -->|moon-safe| Moon_Safe

    B_Puzzle1 -->|b_puzzle2| B_Puzzle2
    B_Puzzle2 -.->|AUTO 2+ sites| Triangulation

    Back_Home_Armour -->|cogs-elite| Cogs_Elite
    Back_Home_Cogs -->|cogs-elite| Cogs_Elite
    Back_Home_Medless -->|cogs-elite| Cogs_Elite
    Back_Home_Old -->|cogs-elite| Cogs_Elite

    Blackmail_Ending_Open -->|choice| Choice

    Blueprints -->|fissure-navigation| Fissure_Navigation
    Call_Cogs -->|cogs-elite| Cogs_Elite

    Capture -->|hadzischan-ship| Hadzischan_Ship

    Check1P -->|back-home-medless| Back_Home_Medless
    Check1P -->|medicine tokens| Medicine

    Choice -->|continue| End_3
    Choice -->|continue| End_4
    Choice -.->|AUTO Blackmail token| End_1
    Choice -.->|AUTO Genocide token| End_2

    Choice_of_Governance -->|cognoscenti| Cognoscenti
    Choice_of_Governance -->|starheg-permission| Starheg_Permission

    Cognoscenti -->|ship-control| Cognoscenti_Ship_Control
    Cognoscenti -->|starheg-permission| Starheg_Permission

    Cognoscenti_Ship_Control -->|navigation| Cognoscenti_Navigation
    Cognoscenti_Navigation -->|moon-safe| Moon_Safe

    Cogs_Elite -->|rnd| RnD
    Continue_Choice -->|hadzischan-ship| Hadzischan_Ship

    Control_Block -.->|AUTO 2+ sites| Triangulation
    Control_Ship_1 -->|blackmail-ending-open| Blackmail_Ending_Open
    Control_Ship_2 -->|discover-conspiracy| Discover_Conspiracy

    Convince_Soldiers -->|blackmail-ending-open| Blackmail_Ending_Open
    Convince_Soldiers -->|prepare| Prepare

    Correlation -->|choice-of-governance| Choice_of_Governance

    Discover_Conspiracy -->|approach-soldiers Grace token| Approach_Soldiers
    Discover_Conspiracy -->|prepare| Prepare

    Discover_Hyperdrive -->|explore-further| Explore_Further
    Explore_Further -->|anger-soldiers| Anger_Soldiers

    Find_Trigger -.->|AUTO 2+ sites| Triangulation

    Fissure_Navigation -->|moon-crash| Moon_Crash
    Fissure_Navigation -->|moon-safe| Moon_Safe

    FreeRoam -->|discover-conspiracy| Discover_Conspiracy

    Hadzischan_Interaction -->|fail| Capture
    Hadzischan_Interaction -->|pass| Continue_Choice

    Hadzischan_Ship -->|seeker-attack| Seeker_Attack

    Imprisoned -->|discover-hyperdrive| Discover_Hyperdrive

    Interrogation -->|freeroam| FreeRoam
    Interrogation -->|imprisoned| Imprisoned
    Interrogation_Skipped -->|freeroam| FreeRoam

    Landing_Choice -->|back-home-medless| Back_Home_Medless
    Landing_Choice -->|moon-crash| Moon_Crash

    Medicine -->|back-home-medless| Back_Home_Medless

    Moon -->|moon-crash| Moon_Crash
    Moon -->|moon-safe| Moon_Safe

    Moon_Crash -->|attempt-fix| Attempt_Fix

    Moon_Safe -->|puzzle1| Puzzle1
    Moon_Safe -->|puzzle2| Puzzle2

    Old_Ship -->|blueprints| Blueprints
    Old_Ship -->|fissure-navigation| Fissure_Navigation

    Otobenege -.->|AUTO| Site_A
    Otobenege -.->|AUTO| Site_B
    Otobenege -.->|AUTO| Site_C

    Prepare -->|control-ship-1| Control_Ship_1
    Prepare -->|control-ship-2| Control_Ship_2

    Puzzle1 -->|check1p| Check1P
    Puzzle2 -->|check1p| Check1P

    RnD -->|otobenege| Otobenege

    Seeker_Attack -->|interrogation-skipped Grace token| Interrogation_Skipped
    Seeker_Attack -->|interrogation| Interrogation

    Site_A -->|admin-block-cubicle| Admin_Block_Cubicle
    Site_A -->|admin-block-lounge| Admin_Block_Lounge
    Site_A -->|control-block| Control_Block
    Site_A -->|diner| Diner

    Site_B -->|b_puzzle1| B_Puzzle1
    Site_C -->|find-trigger| Find_Trigger
    Site_D -->|hadzischan-interaction| Hadzischan_Interaction

    Starheg_Permission -->|armoured-ship| Armoured_Ship
    Starheg_Permission -->|old-ship| Old_Ship

    Triangulation -->|site-d| Site_D

    style B_Puzzle2 fill:#51cf66,color:#000
    style Check1P stroke:#4dabf7,stroke-width:2px
    style Control_Block fill:#51cf66,color:#000
    style Discover_Conspiracy stroke:#4dabf7,stroke-width:2px
    style Find_Trigger fill:#51cf66,color:#000
    style Fissure_Navigation stroke:#4dabf7,stroke-width:2px
    style Otobenege fill:#51cf66,color:#000
    style Seeker_Attack stroke:#4dabf7,stroke-width:2px
    style Correlation fill:#ffd43b,stroke:#333,stroke-width:4px
    style Choice fill:#ff6b6b,stroke:#333,stroke-width:4px

```