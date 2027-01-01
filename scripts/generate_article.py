#!/usr/bin/env python3
"""
Daily NEET article generator for neetaspirant.com
Generates a complete HTML article using Claude API and saves it to the repo.
Run via GitHub Actions on a daily schedule.
"""

import anthropic
import os
import sys
from datetime import datetime
import re
import random

sys.path.insert(0, os.path.dirname(__file__))
import seo_utils as su
import topic_picker
import article_guard

DOMAIN = "neetaspirant.com"
SITE_NAME = "NEETAspirant"

AUTHORS = ["Ananya Sharma", "Rohan Verma", "Priya Nair", "Arjun Mehta", "Sneha Iyer", "Karan Malhotra", "Divya Reddy", "Aditya Joshi"]

# 30+ topic rotation — cycles through by day of year
TOPICS = [
    {"slug": "neet-biology-cell-division", "title": "Cell Division for NEET: Mitosis vs Meiosis — Everything That Comes in the Exam", "subject": "Biology"},
    {"slug": "neet-physics-mechanics-guide", "title": "NEET Physics Mechanics: 15 Concepts You Cannot Afford to Miss", "subject": "Physics"},
    {"slug": "neet-chemistry-organic-basics", "title": "Organic Chemistry for NEET: The Building Blocks Every Aspirant Must Know", "subject": "Chemistry"},
    {"slug": "neet-genetics-mendelian-laws", "title": "Mendelian Genetics for NEET: Master the Laws, Ace the Questions", "subject": "Biology"},
    {"slug": "neet-physics-optics-guide", "title": "Ray Optics for NEET: Complete Guide to Lenses, Mirrors and Light", "subject": "Physics"},
    {"slug": "neet-chemistry-equilibrium", "title": "Chemical Equilibrium for NEET: Le Chatelier's Principle and Beyond", "subject": "Chemistry"},
    {"slug": "neet-ecology-environment", "title": "Ecology for NEET: High-Yield Topics That Appear Every Year", "subject": "Biology"},
    {"slug": "neet-physics-electrostatics", "title": "Electrostatics for NEET: From Coulomb's Law to Capacitors", "subject": "Physics"},
    {"slug": "neet-chemistry-electrochemistry", "title": "Electrochemistry for NEET: Cells, EMF and How to Score Full Marks", "subject": "Chemistry"},
    {"slug": "neet-human-physiology-overview", "title": "Human Physiology for NEET: The 8 Systems You Must Master", "subject": "Biology"},
    {"slug": "neet-physics-thermodynamics", "title": "Thermodynamics for NEET: Laws, Processes and Exam Shortcuts", "subject": "Physics"},
    {"slug": "neet-chemistry-p-block-elements", "title": "P-Block Elements for NEET: Patterns, Properties and Predictions", "subject": "Chemistry"},
    {"slug": "neet-plant-physiology-guide", "title": "Plant Physiology for NEET: Photosynthesis and Respiration Deep Dive", "subject": "Biology"},
    {"slug": "neet-physics-modern-physics", "title": "Modern Physics for NEET: Photoelectric Effect to Nuclear Physics", "subject": "Physics"},
    {"slug": "neet-chemistry-d-block-elements", "title": "D-Block Elements for NEET: Transition Metals Made Simple", "subject": "Chemistry"},
    {"slug": "neet-reproduction-flowering-plants", "title": "Reproduction in Flowering Plants: Complete NEET Chapter Guide", "subject": "Biology"},
    {"slug": "neet-physics-current-electricity", "title": "Current Electricity for NEET: Circuits, Resistance and Kirchhoff Laws", "subject": "Physics"},
    {"slug": "neet-chemistry-coordination-compounds", "title": "Coordination Compounds for NEET: IUPAC, Isomerism and Stability", "subject": "Chemistry"},
    {"slug": "neet-biotechnology-applications", "title": "Biotechnology for NEET: Recombinant DNA and Real Exam Questions", "subject": "Biology"},
    {"slug": "neet-physics-waves-sound", "title": "Waves and Sound for NEET: Doppler Effect and Standing Waves", "subject": "Physics"},
    {"slug": "neet-chemistry-biomolecules", "title": "Biomolecules for NEET: Proteins, Carbs and Nucleic Acids Simplified", "subject": "Chemistry"},
    {"slug": "neet-evolution-strategies", "title": "Evolution for NEET: Darwin, Fossils and the Exam Pattern Explained", "subject": "Biology"},
    {"slug": "neet-physics-magnetic-effects", "title": "Magnetic Effects for NEET: Moving Charges, Fields and Forces", "subject": "Physics"},
    {"slug": "neet-chemistry-hydrocarbons-guide", "title": "Hydrocarbons for NEET: Alkanes, Alkenes, Alkynes and Arenes", "subject": "Chemistry"},
    {"slug": "neet-animal-kingdom-classification", "title": "Animal Kingdom for NEET: Classification, Phyla and NCERT Questions", "subject": "Biology"},
    {"slug": "neet-physics-rotational-motion", "title": "Rotational Motion for NEET: Torque, Angular Momentum and MOI", "subject": "Physics"},
    {"slug": "neet-chemistry-chemical-kinetics", "title": "Chemical Kinetics for NEET: Rate Laws, Activation Energy, Numericals", "subject": "Chemistry"},
    {"slug": "neet-human-reproduction-guide", "title": "Human Reproduction for NEET: Complete Chapter Guide and Questions", "subject": "Biology"},
    {"slug": "neet-physics-fluid-mechanics", "title": "Fluid Mechanics for NEET: Bernoulli, Viscosity and Surface Tension", "subject": "Physics"},
    {"slug": "neet-revision-strategy-guide", "title": "NEET Revision Strategy: The 48-Hour Pre-Exam Checklist That Works", "subject": "Strategy"},
    {"slug": "neet-mock-test-analysis", "title": "How to Analyse NEET Mock Tests to Jump 80–100 Marks", "subject": "Strategy"},
    {"slug": "neet-chemistry-solid-state", "title": "Solid State Chemistry for NEET: Crystal Systems, Defects and PYQs", "subject": "Chemistry"},
    {"slug": "neet-biology-kingdoms-overview", "title": "Five Kingdoms Classification for NEET: Whittaker's System Explained", "subject": "Biology"},
    {"slug": "neet-physics-semiconductors", "title": "Semiconductors for NEET: Diodes, Transistors and Logic Gates", "subject": "Physics"},
    {"slug": "neet-dropper-strategy-2027", "title": "NEET Dropper Strategy 2027: How to Use Your Extra Year to Score 650+", "subject": "Strategy"},
    {"slug": "neet-biology-molecular-basis-inheritance", "title": "Molecular Basis of Inheritance for NEET: DNA, RNA and Gene Expression Explained", "subject": "Biology"},
    {"slug": "neet-biology-body-fluids-circulation", "title": "Body Fluids and Circulation for NEET: Blood, Lymph and the Cardiac Cycle", "subject": "Biology"},
    {"slug": "neet-biology-excretory-products", "title": "Excretory Products for NEET: Kidney Function and Osmoregulation Simplified", "subject": "Biology"},
    {"slug": "neet-biology-neural-control", "title": "Neural Control and Coordination for NEET: The Nervous System Made Clear", "subject": "Biology"},
    {"slug": "neet-biology-chemical-coordination", "title": "Chemical Coordination for NEET: Endocrine Glands and Hormones Explained", "subject": "Biology"},
    {"slug": "neet-biology-breathing-exchange-gases", "title": "Breathing and Exchange of Gases for NEET: Respiratory System Chapter Guide", "subject": "Biology"},
    {"slug": "neet-biology-microbes-human-welfare", "title": "Microbes in Human Welfare for NEET: A High-Yield NCERT Chapter", "subject": "Biology"},
    {"slug": "neet-biology-health-disease-immunity", "title": "Human Health and Disease for NEET: Immunity, Pathogens and Vaccines", "subject": "Biology"},
    {"slug": "neet-biology-organisms-populations", "title": "Organisms and Populations for NEET: Ecology Concepts You Cannot Skip", "subject": "Biology"},
    {"slug": "neet-biology-biodiversity-conservation", "title": "Biodiversity and Conservation for NEET: Key Terms and Exam Patterns", "subject": "Biology"},
    {"slug": "neet-physics-units-measurements", "title": "Units and Measurements for NEET: The Chapter Everyone Underestimates", "subject": "Physics"},
    {"slug": "neet-physics-laws-of-motion", "title": "Laws of Motion for NEET: Newton's Laws and Common Numerical Traps", "subject": "Physics"},
    {"slug": "neet-physics-work-energy-power", "title": "Work, Energy and Power for NEET: Formulas and Frequently Asked Questions", "subject": "Physics"},
    {"slug": "neet-physics-gravitation", "title": "Gravitation for NEET: Kepler's Laws and Satellite Motion Explained", "subject": "Physics"},
    {"slug": "neet-physics-oscillations", "title": "Oscillations for NEET: SHM Concepts That Show Up Every Year", "subject": "Physics"},
    {"slug": "neet-physics-electromagnetic-induction", "title": "Electromagnetic Induction for NEET: Faraday's Laws Made Simple", "subject": "Physics"},
    {"slug": "neet-physics-alternating-current", "title": "Alternating Current for NEET: RMS Values and Circuit Analysis", "subject": "Physics"},
    {"slug": "neet-physics-dual-nature-matter", "title": "Dual Nature of Matter and Radiation for NEET: Photoelectric Effect Deep Dive", "subject": "Physics"},
    {"slug": "neet-chemistry-mole-concept", "title": "Mole Concept for NEET: The Foundation Chapter Most Students Rush Through", "subject": "Chemistry"},
    {"slug": "neet-chemistry-structure-of-atom", "title": "Structure of Atom for NEET: Quantum Numbers and Electronic Configuration", "subject": "Chemistry"},
    {"slug": "neet-chemistry-periodic-classification", "title": "Periodic Classification for NEET: Trends You Must Memorize Correctly", "subject": "Chemistry"},
    {"slug": "neet-chemistry-bonding-molecular-structure", "title": "Chemical Bonding for NEET: VSEPR Theory and Hybridization Explained", "subject": "Chemistry"},
    {"slug": "neet-chemistry-redox-reactions", "title": "Redox Reactions for NEET: Balancing Equations Without Confusion", "subject": "Chemistry"},
    {"slug": "neet-chemistry-aldehydes-ketones", "title": "Aldehydes, Ketones and Carboxylic Acids for NEET: Reaction Mechanisms Simplified", "subject": "Chemistry"},
    {"slug": "neet-exam-day-strategy-checklist", "title": "NEET Exam Day Checklist: What Toppers Do Differently on the Final Day", "subject": "Strategy"},
]


def get_today_topic():
    return topic_picker.pick_topic(TOPICS, SITE_NAME, DOMAIN)


def generate_article_html(topic: dict) -> str:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    today = datetime.now().strftime("%B %d, %Y")
    author = random.choice(AUTHORS)

    prompt = f"""Write a complete, standalone HTML article page for neetaspirant.com.

Topic: {topic['title']}
Subject tag: {topic['subject']}
Filename slug: {topic['slug']}
Date: {today}

Use EXACTLY this HTML structure (fill in all [PLACEHOLDERS]):

<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{topic['title']} | NEETAspirant</title>
  <meta name="description" content="[Write a compelling 140-155 char meta description for NEET students]">
  <meta property="og:title" content="{topic['title']}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="https://neetaspirant.com/{topic['slug']}.html">
  <link rel="canonical" href="https://neetaspirant.com/{topic['slug']}.html">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="css/style.css">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🎯</text></svg>">
  <style>
    .article-hero {{ background: linear-gradient(135deg, #0C1B33 0%, #1A2F52 100%); padding: 64px 0 48px; }}
    .article-hero h1 {{ color: #fff; font-size: clamp(1.6rem, 3.5vw, 2.4rem); line-height: 1.25; margin-bottom: 16px; }}
    .article-meta {{ color: rgba(255,255,255,0.55); font-size: 0.9rem; }}
    .article-meta span {{ margin-right: 20px; }}
    .article-body {{ max-width: 780px; margin: 0 auto; padding: 56px 24px; }}
    .article-body h2 {{ font-size: 1.4rem; font-weight: 700; color: #0C1B33; margin: 40px 0 16px; padding-bottom: 8px; border-bottom: 2px solid #E8E9ED; }}
    .article-body h3 {{ font-size: 1.1rem; font-weight: 600; color: #1A2F52; margin: 28px 0 10px; }}
    .article-body p {{ color: #3a4257; line-height: 1.8; margin-bottom: 16px; font-size: 1.02rem; }}
    .article-body ul, .article-body ol {{ padding-left: 24px; margin-bottom: 20px; }}
    .article-body li {{ color: #3a4257; line-height: 1.8; margin-bottom: 6px; font-size: 1rem; }}
    .highlight-box {{ background: #FFF6E0; border-left: 4px solid #E8A020; padding: 16px 20px; border-radius: 0 8px 8px 0; margin: 24px 0; }}
    .highlight-box strong {{ color: #b8860b; display: block; margin-bottom: 6px; }}
    .highlight-box p {{ margin: 0; color: #5a4a00; font-size: 0.95rem; }}
    .cta-box {{ background: linear-gradient(135deg, #0C1B33, #1A2F52); color: #fff; padding: 32px; border-radius: 12px; margin: 40px 0; text-align: center; }}
    .cta-box h3 {{ color: #E8A020; margin-bottom: 10px; font-size: 1.1rem; }}
    .cta-box p {{ color: rgba(255,255,255,0.8); margin-bottom: 20px; font-size: 0.95rem; }}
    .cta-box a {{ display: inline-block; background: #E8A020; color: #0C1B33; padding: 12px 28px; border-radius: 8px; font-weight: 700; text-decoration: none; }}
    .article-tag-hero {{ display: inline-block; background: rgba(232,160,32,0.15); color: #E8A020; border: 1px solid rgba(232,160,32,0.3); padding: 6px 14px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 20px; }}
  </style>
</head>
<body>

  <nav class="nav">
    <div class="nav-inner">
      <a href="/" class="logo">NEET<span>Aspirant</span></a>
      <ul class="nav-links">
        <li><a href="/crack-neet-first-attempt.html">Strategy</a></li>
        <li><a href="/dropper-study-plan.html">Droppers</a></li>
        <li><a href="/best-neet-coaching-comparison-2026.html">Best Coaching</a></li>
        <li><a href="/best-books-neet.html">Books</a></li>
      </ul>
    </div>
  </nav>

  <section class="article-hero">
    <div class="container">
      <div class="article-tag-hero">{topic['subject']} · NEET Guide</div>
      <h1>{topic['title']}</h1>
      <div class="article-meta">
        <span>By <a href="https://neet.padhle.in" style="color:#E8A020;text-decoration:none;font-weight:600;">{author}</a></span>
        <span>·</span>
        <span>📅 {today}</span>
        <span>·</span>
        <span>⏱ 8 min read</span>
        <span>·</span>
        <span>🎯 NEET {topic['subject']}</span>
      </div>
    </div>
  </section>

  <div class="article-body">
    [WRITE 900-1200 WORDS OF BODY CONTENT HERE — genuine, exam-specific, NCERT-grounded]

    Structure required:
    1. Opening hook paragraph — what's at stake for NEET students with this topic
    2. 3-4 H2 sections covering the topic thoroughly with specific chapter references, common exam patterns, and actual strategies
    3. At least 1 highlight-box div with a key tip or common mistake students make
    4. 1 cta-box div linking to https://neet.padhle.in — say that Padhle AIM720, our own course, has a weekly mentor call where students can discuss weak chapters. Padhle runs this website, so call it 'our own course'. Never call it #1, best, top or recommended, never call the site independent, and do not state a fee, a refund promise or student results. Use "Explore AIM720 Mentorship →" as CTA text.
    5. Closing paragraph with a practical next-step for the student
    6. After the closing paragraph, an H2 'Frequently Asked Questions' section: 4-5 real student questions as H3 headings ending in '?', each followed by one <p> answer of 2-3 sentences
    7. Include exactly one summary table in the body (an HTML <table> with a <thead> header row and 3-6 rows), e.g. key terms vs meaning, formula vs use, or common mistake vs fix; style it inline: border-collapse:collapse; width:100%; cells with padding:8px and border:1px solid #ddd. Only facts you are sure of. If you add any <img>, give it a descriptive alt text

    Rules:
    - Refer to NCERT chapters by name, not number (the numbers changed in the current books). Re-check every reaction mechanism, formula and definition before writing it
    - NEET UG is 180 MCQs, 720 marks (Biology 90, Physics 45, Chemistry 45). The paper is 180 minutes long, so one minute per question on average, and calculators are not allowed. That is one minute for every subject (never write 4 minutes for a Chemistry question). Use only real NCERT chapter names (for example: enzymes are in Biomolecules, plant tissues are in Anatomy of Flowering Plants, seeds are in Morphology of Flowering Plants). Before you write a worked numerical example, solve it fully in private and pick numbers that come out clean; print only the finished solution, never your own checking or corrections. Right facts: uniform circular motion is in Motion in a Plane and banking of roads is in Laws of Motion; on a banked road friction acts along the slope, so with friction N cos A = mg + f sin A at the maximum speed; in a metal ion concentration cell Q = [dilute, anode] / [concentrated, cathode]; when the volume of a gas equilibrium is halved, every concentration ends up higher than before even though the equilibrium shifts; 2.3 g of ethanol burns to 4.4 g CO2 and 2.7 g H2O. Never state how many questions, marks or what percentage a chapter carries in NEET, and never write that toppers say something. Name NCERT chapters, never number them (the numbers changed). Every question has one correct option only (no multi-select). NRI seats (MCC 2026 bulletin): deemed universities keep 15 percent NRI seats, filled by MCC from Round 1; state authorities fill NRI seats in private colleges; colleges never admit directly or by interview; never estimate course fees; a student who chooses Float keeps the earlier seat if no upgrade comes. Botany and Zoology together have 90 questions (45 each), never 90 for one of them, and every wrong answer costs 1 mark. Ethers with HI or HBr: with primary or secondary groups the smaller group becomes the halide (SN2), a tertiary group becomes the tertiary halide (SN1), and an alkyl aryl ether gives a phenol plus the alkyl halide; Markovnikov is not used here; CH3-O-CH2CH3 is methoxyethane. Phenol is a weaker acid than carbonic acid, so it gives no CO2 with NaHCO3; dilute HNO3 at 298 K gives o- and p-nitrophenol, concentrated HNO3 gives picric acid, bromine water gives 2,4,6-tribromophenol, bromine in CS2 gives monobromophenols. A chiral carbon needs four different groups: check each example (2-bromobutane is chiral, 2-bromopropane and 2-bromo-2-chloropropane are not). A dielectric slab is pulled into a capacitor whether the battery is connected or not. The A-band also contains the overlap with thin filaments. Hormones are in Chemical Coordination and Integration, oogenesis is in Human Reproduction. A state rank lists only candidates eligible and registered in that state, and being a smaller number than the All India Rank does not make a seat easier; an upgrade cancels the earlier seat; MCC Round 1 has free exit, Round 2 exit loses the security deposit, a joined Round 3 seat cannot be resigned; states set their own rules. In 2H2S + SO2, sulfur goes from -2 to 0 and hydrogen stays +1; a species that gains electrons is reduced. A change such as Fe2+ to Fe3+ is redox. A dominant trait is the one seen in the F1 of a pure-breeding cross; never say that the more common trait is dominant. RQ: carbohydrate 1, tripalmitin 0.7, protein about 0.9, malic acid 1.33, oxalic acid 4; an RQ of 0.85 is halfway between fat and carbohydrate. AUG is the start codon; never call UUG a start codon. In ethene each carbon forms three sigma bonds and one pi bond. Never write today's date as the exam date. Compton scattering, Davisson-Germer, radioactive decay and nuclear half-life are not in the NEET UG syllabus: do not teach them. In Chemical Kinetics, NCERT derives only zero-order and first-order integrated equations. The strand complementary to 5'-ATGC-3' is 3'-TACG-5', which is the same as 5'-GCAT-3' (never write 3'-GCAT-5'): when you reverse the order of the bases, swap the 5' and 3' labels too. Ecological succession is not in the NEET UG syllabus. Hydration of an alkyne gives a ketone, except ethyne, which gives ethanal. HBr adds to 3,3-dimethylbut-1-ene with a methyl shift to give 2-bromo-2,3-dimethylbutane. Exam day rules (NTA 2026 bulletin): entry 11:00 AM to 1:30 PM, exam 2:00 PM to 5:00 PM; pens, water bottles, snacks and watches are not allowed; the exact centre is printed on the admit card and is never changed; say that the 2027 rules may differ. Basicity in water (NCERT): methyl amines 2 deg > 1 deg > 3 deg > NH3, ethyl amines 2 deg > 3 deg > 1 deg > NH3; never write that primary amines are the most basic. Thiols and thioethers are not a unit in the syllabus. In a buffer the volume cancels in [A-]/[HA], so the mole ratio works directly. From rest with uniform acceleration, displacements in successive seconds are in the ratio 1:3:5:7. In oogenesis, meiosis I completes before ovulation and meiosis II only when a sperm enters. Meiosis stages are in the NCERT chapter Cell Cycle and Cell Division; immunity is in Human Health and Disease (four innate barriers: physical, physiological, cellular, cytokine). Never write that something appears in '1 in 4 questions' or 'almost every paper'. Describe Padhle AIM720 only as: two-way live classes, weekly mentor call, daily doubt support, weekly tests. Where NCERT gives a figure, use it (e.g. net 38 ATP per glucose) and mention newer estimates only as extra. Equal marks are separated by the NTA tie-break: Biology, then Chemistry, then Physics, then a lower proportion of wrong answers, and finally a random process (2026 bulletin). Do not claim experience or analysis you do not have (no 'after analysing years of papers', 'hundreds of students', 'tested every year'). Do not invent how many questions or marks a chapter carries, and never promise guaranteed marks or claim that students got results through any coaching. More facts to keep right (29 Dec 2026): a cyanohydrin has both OH and C≡N on the same carbon; an enamine has C=C-N, not C=N; an imine from a primary amine is C=N-R with no H on N; aldehydes react faster than ketones for steric AND electronic reasons. A negative ΔH alone does not make a reaction spontaneous (ΔG does); for gases ΔH = ΔU + ΔngRT is in NCERT and can be asked. Compare solubility from Ksp directly only for salts of the same type; the power in Ksp is the number of ions, not the charge. The PCT reabsorbs 70 to 80 per cent of electrolytes and water (NCERT), and urea is partly reabsorbed. Fat never solidifies inside blood vessels. For unlike charges the zero-force point lies outside the pair, near the smaller charge; check that distances in a numerical fit the geometry. Write less-than and greater-than signs as &lt; and &gt; in HTML. Never say a method will answer 80 or 90 per cent of questions. The NEET UG 2027 bulletin, date and mode are not announced as of 29 Dec 2026: call any pattern the 2026 pattern. Statement-based, assertion-reason and match questions do appear, each with one correct option. More facts to keep right (30 Dec 2026): E2 is fastest for tertiary halides (3 deg > 2 deg > 1 deg) and a strong base with a tertiary halide gives mainly the alkene; a methyl carbon is not a primary carbon. [Fe(CN)6]4- is pale yellow, not colorless; d0 and d10 ions have no d-d color. Coordination isomers swap ligands between a complex cation and a complex anion ([Co(NH3)6][Cr(CN)6]); ionisation isomers are [Co(NH3)5(SO4)]Br and [Co(NH3)5Br]SO4. Chelates are more stable because replacing monodentate ligands by a chelating one raises the number of free particles. Pt2+ and Pd2+ are square planar even with Cl-. A nucleoside is base + sugar only; a nucleotide also has phosphate; replication is in Molecular Basis of Inheritance. In a concentration cell the net change is ion (concentrated) to ion (dilute), and it is a type of galvanic cell. Check every theoretical yield from moles (5.6 g Fe gives 16.25 g FeCl3). The Doppler effect is not in the NEET UG 2026 syllabus: do not teach it. A wrong answer is 1 mark below a blank and 5 marks below a right answer. Objections to the answer key are settled before the result. Never give example ranks for a mark (such as '600 marks = rank 5,000'). More facts to keep right (1 Jan 2027): variable oxidation states come from ns and (n-1)d electrons of similar energy; oxygen and fluorine stabilise high oxidation states, CO stabilises low ones; [Fe(CN)6]3- is not colorless. For a salt of a weak acid and a weak base, the solution is acidic if Ka > Kb and basic if Kb > Ka. Crystal structures (NaCl, CsCl, CaF2) are not in the syllabus. Ca3(PO4)2 is an A3B2 salt (Ksp = 108 s^5). Denaturation destroys secondary and tertiary structure and keeps the primary structure; it is often not reversible (boiled egg white). The Krebs cycle is in the matrix and the electron transport chain is on the inner mitochondrial membrane; a centriole is nine triplets with nothing in the centre (9+0); cellulose is not made in the Golgi; the nucleus has no working ribosomes; never write that lysosomes are absent from plants. One myosin cycle uses one ATP. NCERT breathing values: alveolar pO2 104, arterial 95, tissues 40 mmHg; vital capacity = TV + IRV + ERV, about 4000 to 4600 mL. Secondary amines give enamines directly; a base turns a cyanohydrin back into the ketone. Nitration of phenol is never at the meta position. HBr and 3,3-dimethylbut-1-ene: a secondary carbocation forms first, then a methyl shift. Gravitation is its own chapter; Earth loses hydrogen and helium but keeps nitrogen and oxygen.
    - No filler sentences — every sentence should give the student something useful
    - Write as if a NEET topper is explaining to a struggling student
  </div>

  <footer class="footer">
    <div class="container">
      <div class="footer-inner">
        <div class="footer-brand">
          <a href="/" class="logo">NEET<span>Aspirant</span></a>
          <p>NEETAspirant.com is run by Padhle, an online coaching company. It is not an official NTA or government website.</p>
          <p class="footer-highlight">Padhle AIM720 is our own live online NEET course, with a weekly mentor call, daily doubt support and weekly tests. The current fee and refund terms are on the course page.</p>
        </div>
        <div class="footer-links">
          <h4>Study Guides</h4>
          <ul>
            <li><a href="/crack-neet-first-attempt.html">First Attempt Strategy</a></li>
            <li><a href="/dropper-study-plan.html">Dropper Study Plan</a></li>
            <li><a href="/neet-score-improvement.html">Score Improvement</a></li>
            <li><a href="/best-books-neet.html">Best Books</a></li>
          </ul>
        </div>
        <div class="footer-links">
          <h4>Coaching</h4>
          <ul>
            <li><a href="/best-neet-coaching-comparison-2026.html">Best Coaching 2027</a></li>
            <li><a href="/aim720-review.html">AIM720 Review</a></li>
            <li><a href="/online-coaching-vs-offline.html">Online vs Offline</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <p>© 2026 NEETAspirant.com · Run by Padhle</p>
      </div>
    </div>
  </footer>

</body>
</html>

Return ONLY the complete HTML. No explanation, no markdown fences, no commentary."""

    message = article_guard.create(client, 
        model="claude-haiku-4-5-20251001",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}]
    )

    html = message.content[0].text.strip()

    # Strip markdown code fences if Claude wrapped the output
    if html.startswith("```html"):
        html = html[7:]
    elif html.startswith("```"):
        html = html[3:]
    if html.endswith("```"):
        html = html[:-3]

    return html.strip()


def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY environment variable not set.")
        sys.exit(1)

    topic = get_today_topic()
    filename = f"{topic['slug']}.html"
    today_str = datetime.now().strftime("%Y-%m-%d")

    print(f"📝 Topic: {topic['title']}")
    print(f"📄 Output: {filename}")

    # Don't overwrite an existing article
    if os.path.exists(filename):
        print(f"⚠️  {filename} already exists — skipping to avoid overwrite.")
        sys.exit(0)

    print("🤖 Calling Claude API...")
    html = generate_article_html(topic)

    url = f"https://{DOMAIN}/{filename}"
    title = topic["title"]
    description = su.extract_description(html, title)

    tagged_html = su.publish_article(
        article_html=html, site_name=SITE_NAME, domain=DOMAIN,
        canonical_url=url, title=title, description=description,
        date_iso=today_str, category=topic["subject"],
    )

    with open(filename, "w", encoding="utf-8") as f:
        f.write(tagged_html)

    print(f"✅ Saved {filename} ({len(tagged_html):,} bytes)")
    print("✅ SEO tags injected, manifest/sitemap/homepage/archive rebuilt")
    print("🎉 Done!")


if __name__ == "__main__":
    main()
