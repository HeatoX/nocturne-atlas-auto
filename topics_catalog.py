"""Curated high-CTR Sleep Documentary catalog for Nocturne Atlas (English US/UK)."""

from __future__ import annotations

from typing import Dict, List

SLEEP_TOPICS: List[Dict[str, str]] = [
    # --- ANCIENT HISTORY ---
    {"pillar": "ancient_history", "title": "A Quiet Night Inside Ancient Alexandria's Great Library", "hook": "Walk through candlelit marble halls where the memory of the ancient world slept."},
    {"pillar": "ancient_history", "title": "What Everyday Life Was Really Like in Ancient Rome After Sunset", "hook": "When the forums emptied and oil lamps flickered across the cobblestones of Rome."},
    {"pillar": "ancient_history", "title": "The Silent Journeys of the Silk Road Caravans Under the Desert Stars", "hook": "Follow a slow camel caravan across the cool night sands between Samarkand and Chang'an."},
    {"pillar": "ancient_history", "title": "Inside the Hanging Gardens of Babylon on a Warm Rainy Evening", "hook": "Stone terraces, quiet water channels, and the scent of cedar drifting through ancient Mesopotamia."},
    {"pillar": "ancient_history", "title": "How Medieval Monks Illuminated Manuscripts by Candlelight", "hook": "The slow, rhythmic scratching of quills and gold leaf inside a silent winter scriptorium."},
    {"pillar": "ancient_history", "title": "A Peaceful Voyage Along the Ancient Nile River by Felucca", "hook": "Drifting past sandstone temples and reeds under a silver Egyptian moon."},
    {"pillar": "ancient_history", "title": "The Quiet Architecture of Ancient Athens in the Golden Age", "hook": "White marble, olive groves, and gentle conversations beneath the Acropolis."},
    {"pillar": "ancient_history", "title": "Winter Nights in a Viking Longhouse by the Fire", "hook": "Snow falling softly outside while woodsmoke and quiet sagas warm the timber hall."},
    {"pillar": "ancient_history", "title": "The Lost Gardens and Tea Houses of Ancient Kyoto", "hook": "Paper lanterns, rain on moss gardens, and the stillness of Heian-era Japan."},
    {"pillar": "ancient_history", "title": "How Ancient Polynesian Navigators Read the Night Sky", "hook": "Gliding across a calm Pacific swell guided only by star paths and warm trade winds."},
    {"pillar": "ancient_history", "title": "The Forgotten Observatory of Ancient Samarkand", "hook": "Measuring the slow turning of the heavens with giant marble sextants in the night."},
    {"pillar": "ancient_history", "title": "A Rainy Evening in 14th-Century Venice Along the Quiet Canals", "hook": "Lantern reflections rippling softly on dark water as gondolas rest by stone bridges."},
    {"pillar": "ancient_history", "title": "The Silent Stone Roads of the Inca Empire Above the Clouds", "hook": "Walking the mist-wrapped mountain paths of the Andes at twilight."},
    {"pillar": "ancient_history", "title": "Inside a Roman Bathhouse After the Crowds Have Gone", "hook": "Warm steam rising beneath vaulted ceilings in tranquil ancient silence."},
    {"pillar": "ancient_history", "title": "The Quiet Craft of Ancient Persian Astronomers and Gardens", "hook": "Courtyard fountains, star charts, and poetry written under desert skies."},

    # --- DEEP SPACE & COSMOS ---
    {"pillar": "deep_space", "title": "Drifting Past Saturn's Rings in Complete Cosmic Silence", "hook": "A slow, weightless journey through icy rings and golden moons billions of miles from Earth."},
    {"pillar": "deep_space", "title": "What It Feels Like to Float Through Interstellar Space Forever", "hook": "Leaving the warmth of the Sun behind to drift calmly through the velvet dark between stars."},
    {"pillar": "deep_space", "title": "The Quiet Life and Gentle Death of a Distant Star", "hook": "Over billions of calm years, stardust gathers, glows, and returns softly to the cosmos."},
    {"pillar": "deep_space", "title": "Voyager 1: The Loneliest Spacecraft Drifting Beyond the Solar System", "hook": "Fourteen billion miles from home, carrying a golden record through eternal night."},
    {"pillar": "deep_space", "title": "A Slow Journey Across the Frozen Oceans of Europa", "hook": "Beneath miles of silent moon ice lies a dark, tranquil alien sea."},
    {"pillar": "deep_space", "title": "The Pale Blue Dot: Looking Back at Earth from the Edge of the Solar System", "hook": "A tiny mote of dust suspended in a sunbeam, seen from the stillness of deep space."},
    {"pillar": "deep_space", "title": "Inside a Cosmic Nebula Where New Stars Slowly Awaken", "hook": "Vast clouds of violet and gold dust drifting gently across light-years of silence."},
    {"pillar": "deep_space", "title": "What Rain Looks Like on Distant Exoplanets Across the Milky Way", "hook": "Gentle showers of methane, glass, and diamond falling across quiet alien horizons."},
    {"pillar": "deep_space", "title": "A Night on Mars Watching the Blue Sunset Fade to Stars", "hook": "Thin wind over red dunes as two tiny moons cross the Martian night sky."},
    {"pillar": "deep_space", "title": "The Slow Dance of Galaxies Colliding Over a Billion Years", "hook": "So vast and peaceful that not a single star touches another as Milky Way meets Andromeda."},
    {"pillar": "deep_space", "title": "Orbiting the Quiet Dark Side of the Moon in Earthlight", "hook": "Ancient craters bathed in soft silver glow while radio silence wraps the spacecraft."},
    {"pillar": "deep_space", "title": "The Edge of the Observable Universe and What Lies Beyond", "hook": "Drifting softly toward the oldest light ever emitted since the dawn of time."},

    # --- LOST CIVILIZATIONS & QUIET WONDERS ---
    {"pillar": "lost_civilizations", "title": "The Silent Rose-Red City of Petra After the Desert Sun Sets", "hook": "Carved into canyon walls where wind whispers softly through sandstone colonnades."},
    {"pillar": "lost_civilizations", "title": "Angkor Wat: The Jungle Temple City That Slept for Centuries", "hook": "Banyan roots embracing quiet stone towers as tropical rain falls gently at dusk."},
    {"pillar": "lost_civilizations", "title": "The Quiet Mystery of Göbekli Tepe: Earth's Oldest Stone Sanctuary", "hook": "Twelve thousand years ago, under brighter stars, hands carved silent pillars of limestone."},
    {"pillar": "lost_civilizations", "title": "The Submerged Stone Streets of Ancient Heracleion Beneath the Sea", "hook": "Where Pharaohs once sailed, statues now rest peacefully beneath blue Mediterranean currents."},
    {"pillar": "lost_civilizations", "title": "Machu Picchu in the Quiet Mist Before Dawn", "hook": "Cloud forests, carved granite terraces, and the hush of the high Andes."},
    {"pillar": "lost_civilizations", "title": "The Ancient Underground Cities of Cappadocia by Lamplight", "hook": "Carved deep into soft volcanic stone, cool, quiet, and sheltered from the passing centuries."},
    {"pillar": "lost_civilizations", "title": "The Mysterious Stone Circles of Avebury and Stonehenge at Midnight", "hook": "Ancient monoliths aligned with the solstice moon across the quiet English downs."},
    {"pillar": "lost_civilizations", "title": "The Forgotten Desert Libraries of Ancient Timbuktu", "hook": "Hundreds of thousands of fragile manuscripts resting peacefully in earthen chambers."},

    # --- STOIC PHILOSOPHY & STILLNESS ---
    {"pillar": "stoic_philosophy", "title": "Marcus Aurelius Writing Meditations Alone in His Tent at Night", "hook": "Quiet reflections on letting go of worry by the glow of a single Roman oil lamp."},
    {"pillar": "stoic_philosophy", "title": "Seneca's Letters on Time, Stillness, and a Peaceful Mind", "hook": "Ancient wisdom spoken softly to untangle the restless thoughts of the modern day."},
    {"pillar": "stoic_philosophy", "title": "The Tao Te Ching: Resting Like Still Water in the Night", "hook": "Gentle ancient verses on effortlessness, flow, and quiet harmony with the universe."},
    {"pillar": "stoic_philosophy", "title": "Epictetus and the Art of Releasing What You Cannot Control", "hook": "A calm nocturnal meditation on inner freedom, simplicity, and peaceful rest."},
    {"pillar": "stoic_philosophy", "title": "The Quiet Philosophy of Japanese Shinrin-Yoku and Wabi-Sabi", "hook": "Finding peace in imperfection, moonlight on old wood, and the slow rhythm of forest rain."},
    {"pillar": "stoic_philosophy", "title": "How Ancient Philosophers Prepared Their Minds for Deep Sleep", "hook": "Evening rituals from Athens, Rome, and Kyoto designed to quiet the mind before rest."},
]
