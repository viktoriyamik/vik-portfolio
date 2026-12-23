import { ArrowUpRight, Compass, Layers, Eye, Sparkles, ChartColumn, Gamepad2 } from 'lucide-react'
import './WhoIAmSection.css'

const expertise = [
  {
    number: '01', icon: <Compass size={21} strokeWidth={1.7} aria-hidden="true" />,
    title: 'Product strategy & discovery',
    text: 'I connect user needs, product opportunities and technical constraints. I frame the problem, clarify the value proposition, prioritize what matters and turn uncertainty into testable product decisions.'
  },
  {
    number: '02', icon: <Sparkles size={21} strokeWidth={1.7} aria-hidden="true" />,
    title: 'Human–AI experiences & agents',
    text: 'I design AI interactions around genuine user value: useful assistance, explainable recommendations, transparent uncertainty, meaningful control and a thoughtful handoff to people when expertise matters. I also build grounded AI agents that connect questions to data and analytical tools.'
  },
  {
    number: '03', icon: <Eye size={21} strokeWidth={1.7} aria-hidden="true" />,
    title: 'Research, testing & learning',
    text: 'I explore user motivations and behaviours through interviews, task flows, journeys and usability testing. I turn what I learn into clearer interaction models, stronger decisions and focused iterations.'
  },
  {
    number: '04', icon: <Layers size={21} strokeWidth={1.7} aria-hidden="true" />,
    title: 'Interface systems & visual craft',
    text: 'I translate information architecture and service journeys into accessible interfaces, design systems and prototypes. Typography, composition and visual storytelling give those experiences clarity, while technical understanding keeps them feasible.'
  },
  {
    number: '05', icon: <ChartColumn size={21} strokeWidth={1.7} aria-hidden="true" />,
    title: 'Data analytics & machine learning',
    text: 'I explore data, identify patterns and communicate insights through interactive dashboards and data storytelling. I develop predictive models with Python and explore how analytical evidence supports product decisions.'
  },
  {
    number: '06', icon: <Gamepad2 size={21} strokeWidth={1.7} aria-hidden="true" />,
    title: 'Web, Android & game development',
    text: 'I turn design concepts into functional websites, Android applications and playable games, exploring interaction mechanics, progression, feedback and technical implementation.'
  }
]

const principles = [
  { number: '01', title: 'Frame the product opportunity', detail: 'Understand the person, their task, the business context and where technology can add meaningful value.' },
  { number: '02', title: 'Define the experience logic', detail: 'Map decisions, edge cases, information flows and the boundaries between AI assistance and human agency.' },
  { number: '03', title: 'Prototype realistic interactions', detail: 'Turn assumptions into testable journeys, working interfaces and tangible design alternatives, including analytical tools and functional applications.' },
  { number: '04', title: 'Validate and iterate', detail: 'Use evidence, data analysis, feedback and accessibility principles to refine the next important product decision.' }
]

export default function WhoIAmSection() {
  return <section className="vm-about" id="whoami" aria-labelledby="vm-about-title">
    <div className="vm-about-inner">
      <header className="vm-about-header">
        <div className="vm-about-eyebrow"><span aria-hidden="true" className="vm-about-dot"/> ABOUT / VIKTORIYA LIHVOINEN</div>
        <div className="vm-about-hero">
          <div>
            <p className="vm-about-kicker">Who I am</p>
            <h2 id="vm-about-title">I design <em>human-centred AI products.</em></h2>
          </div>
          <div className="vm-about-intro">
            <p className="vm-about-lead">I’m Viktoriya, an <strong>AI Product Designer</strong> who turns complex needs and emerging technologies into useful, considered digital products.</p>
            <p>I work across the product lifecycle—from opportunity framing and research to experience strategy, interaction design, accessible interfaces and working prototypes. My focus is the whole product experience, not an isolated screen.</p>
            <p>My background spans <strong>Business Information Technology, Graphic Design, and Photography</strong>, combining systems thinking with visual communication and storytelling. I bring these perspectives into product design to make complex digital experiences feel intuitive, accessible, and human-centered.</p>
            <p>My work also extends into <strong>data analysis, data visualisation and artificial intelligence</strong>. I use Power BI, Tableau and Python to explore data, create interactive dashboards, develop predictive machine learning models and build AI agents grounded in real data.</p>
            <p>Through web, game and Android development, I explore how design decisions translate into functional digital products, connecting creative thinking with hands-on implementation.</p>
          </div>
        </div>
      </header>
      <section className="vm-focus" aria-labelledby="vm-focus-title">
        <div><span className="vm-about-label">MY PROFESSIONAL FOCUS</span><h3 id="vm-focus-title">Where design, data and technology meet.</h3><p>Connecting human needs, analytical insights and technical possibilities to create meaningful digital experiences.</p></div>
        <svg viewBox="0 0 360 330" role="img" aria-labelledby="focus-svg-title focus-svg-desc">
          <title id="focus-svg-title">Viktoriya’s professional focus</title><desc id="focus-svg-desc">Three overlapping circles connect product design and research, data and AI, and web, Android and game development. Viktoriya’s AI product design focus is at their intersection.</desc>
          <circle cx="119" cy="111" r="104" fill="#d9cce9" fillOpacity=".65" stroke="#9b83b6"/><circle cx="241" cy="111" r="104" fill="#c3d9e8" fillOpacity=".65" stroke="#789eb7"/><circle cx="180" cy="217" r="104" fill="#c3ded0" fillOpacity=".65" stroke="#75a58c"/>
          <g textAnchor="middle" fill="#17392d" fontSize="11">
            <text x="89" y="65" fontSize="15" fontWeight="700">DESIGN</text><text x="89" y="86">Product &amp; UX</text><text x="89" y="101">Research</text><text x="89" y="116">Visual craft</text>
            <text x="271" y="65" fontSize="15" fontWeight="700">DATA &amp; AI</text><text x="271" y="86">Data analysis</text><text x="271" y="101">Machine learning</text><text x="271" y="116">AI agents</text>
            <text x="180" y="91" fontSize="9">Data-informed</text><text x="180" y="104" fontSize="9">design</text>
            <text x="110" y="190" fontSize="9">Interactive</text><text x="110" y="203" fontSize="9">products</text><text x="250" y="190" fontSize="9">Intelligent</text><text x="250" y="203" fontSize="9">applications</text>
            <text x="180" y="141" fontSize="15" fontWeight="750">Viktoriya</text><text x="180" y="157" fontWeight="600">AI Product</text><text x="180" y="170" fontWeight="600">Designer</text>
            <text x="180" y="250" fontSize="15" fontWeight="700">TECHNOLOGY</text><text x="180" y="270">Web development</text><text x="180" y="285">Android development</text><text x="180" y="300">Game development</text>
          </g>
        </svg>
      </section>

      <div className="vm-about-statement">
        <span className="vm-about-label">MY DESIGN POINT OF VIEW</span>
        <p>AI should make a product <em>more useful, understandable and empowering</em>—not simply more automated.</p>
      </div>

      <div className="vm-about-subhead">
        <div><span className="vm-about-label">WHAT I BRING</span><h3>Strategy, research and hands-on product craft.</h3></div>
        <p>I connect product thinking, human–AI interaction, evidence-based design and implementation-aware execution. I also connect analytical insights with functional digital products.</p>
      </div>
      <div className="vm-about-capabilities">
        {expertise.map(item => <article key={item.number}>
          <div className="vm-about-cap-top"><span>{item.number}</span>{item.icon}</div>
          <h4>{item.title}</h4>
          <p>{item.text}</p>
        </article>)}
      </div>


      <section className="vm-about-visual" aria-labelledby="vm-about-visual-title">
        <div className="vm-about-visual-intro">
          <span className="vm-about-label">THE FOUNDATION BEHIND MY UI CRAFT</span>
          <h3 id="vm-about-visual-title">Visual communication is part of the product—not a finishing touch.</h3>
          <p>Graphic design taught me to build hierarchy, rhythm and consistency. Photography sharpened how I think about framing, focus and storytelling. I use both to guide attention and make complex digital experiences easier to understand, without losing sight of usability or accessibility.</p>
        </div>
        <div className="vm-about-visual-grid">
          <article><span>01 / GRAPHIC DESIGN</span><h4>Make information clear.</h4><p>Typography, layout and visual identity help people recognize what matters and navigate with confidence.</p></article>
          <article><span>02 / PHOTOGRAPHY</span><h4>Give every detail a purpose.</h4><p>Composition, light and narrative inform my approach to imagery, art direction and visual focus.</p></article>
          <article><span>03 / PRODUCT APPLICATION</span><h4>Connect craft to usability.</h4><p>I apply that visual foundation to responsive interfaces, accessible components and coherent product systems.</p></article>
        </div>
      </section>


      <section className="vm-about-toolkit" aria-labelledby="vm-about-toolkit-title">
        <div className="vm-about-toolkit-heading">
          <span className="vm-about-label">TOOLS &amp; PLATFORMS</span>
          <h3 id="vm-about-toolkit-title">From design thinking to tangible experiences.</h3>
          <p>I choose tools according to the product, its users and what needs to be tested or delivered.</p>
        </div>
        <div className="vm-about-toolkit-list">
          <div><h4>Product design, research &amp; prototyping</h4><p>Figma, Miro, user journeys, information architecture, interaction flows, design systems and interactive prototypes.</p></div>
          <div><h4>AI-assisted product design</h4><p>OpenAI and Claude for exploring concepts, prototyping AI interactions, evaluating prompts and designing human-in-the-loop and AI-agent experiences. LLM APIs, grounded AI agents and tool orchestration for analytical applications.</p></div>
          <div><h4>Data analysis, visualisation &amp; machine learning</h4><p>Power BI, Tableau, Python, SQL, interactive dashboards, data storytelling and predictive analytics.</p></div>
          <div><h4>Graphic design, typography &amp; photography</h4><p>Typography, visual hierarchy, composition and Adobe Creative Cloud for visual assets, illustration, image and video editing, and layout.</p></div>
          <div><h4>Web implementation &amp; CMS</h4><p>React, HTML, CSS and JavaScript for interactive web experiences; WordPress and Wix for content-managed websites.</p></div>
          <div><h4>Game design &amp; Android development</h4><p>HTML5 Canvas, JavaScript, Web Audio, Java, Android SDK and WebView; game mechanics, player experience and Android application packaging.</p></div>
        </div>
      </section>

      <div className="vm-about-method">
        <div className="vm-about-method-intro">
          <span className="vm-about-label">HOW I WORK</span>
          <h3>From product ambiguity to meaningful interaction.</h3>
          <p>I start with the decision a person needs to make, not the screen that needs to be drawn. My process adapts to the context, keeping user value, feasibility and trust visible from concept to validation.</p>
        </div>
        <ol className="vm-about-steps">
          {principles.map(step => <li key={step.number}><span>{step.number}</span><div><h4>{step.title}</h4><p>{step.detail}</p></div></li>)}
        </ol>
      </div>

      <div className="vm-about-proof">
        <div>
          <span className="vm-about-label">SELECTED PRODUCT THINKING</span>
          <h3>Real problems, connected journeys and responsible AI concepts.</h3>
        </div>
        <div className="vm-about-project-list">
          <p><a href="/case-studies/leaveready/"><strong>LeaveReady ↗</strong></a> is an AI-assisted commute planner that compares routes when travel plans change. I reviewed AI-generated designs, corrected misleading information and designed how the app shows uncertainty while keeping users in control.</p>
          <p><a href="/case-studies/aura/"><strong>AURA Atelier ↗</strong></a> is an AI styling concierge concept that suggests outfits based on a client’s occasion and preferences, with an option to continue with a human boutique advisor.</p>
          <p><a href="/case-studies/cleanpeer/"><strong>CleanPeer ↗</strong></a> is a mobile-first concept for professional cleaners to describe a problem, find practical cleaning guidance and get AI or expert support.</p>
          <p><a href="/case-studies/haesiivooja/"><strong>HaeSiivooja ↗</strong></a> is a cleaning-service marketplace where cleaners can find customers and customers can find and book local cleaning professionals.</p>
          <p><a href="/case-studies/accessbloom/"><strong>AccessBloom ↗</strong></a> is an AI-supported website accessibility checker that helps teams identify barriers, understand their impact and review practical fixes.</p>
          <p><a href="/case-studies/laurea/"><strong>Laurea Digital Living Lab ↗</strong></a> is a website I designed and developed to help students and partners explore the lab’s activities, projects and opportunities. <a href="https://www.digitallivinglab.com/" target="_blank" rel="noopener noreferrer" aria-label="Visit the live Laurea Digital Living Lab website">Visit live website ↗</a></p>
          <p><a href="/case-studies/sakustars-2022/"><strong>SAKUstars 2022 ↗</strong></a> brought one event identity across its WordPress website, owl logo, posters, printed materials and animations. My work combined visual identity, web design, and usability testing.</p>
          <p><a href="/case-studies/helsinki-in-motion/"><strong>Helsinki in Motion ↗</strong></a> connects Power BI dashboards, Python machine learning and a <a href="/mobility-agent/">grounded AI agent</a> for city-bike data analysis.</p>
          <p><a href="/global-energy/"><strong>Global Energy Intelligence ↗</strong></a> explores energy data through interactive Tableau dashboards and data storytelling.</p>
          <p><a href="/case-studies/santas-giftflight/"><strong>Santa’s GiftFlight ↗</strong></a> combines emotional design, game mechanics and Android development.</p>
          <p><a href="/case-studies/pitchmorph/"><strong>PitchMorph ↗</strong></a> explores systems thinking, player interaction and Android development.</p>
        </div>
      </div>

      <div className="vm-about-footer">
        <p>I’m especially interested in AI-native product experiences, human–AI interaction, design systems, accessibility and research that helps teams make confident product decisions. I also enjoy exploring how data analysis, machine learning, AI agents and emerging technologies connect creativity, analytical thinking and technical implementation.</p>
        <div className="vm-about-links"><a href="#work">Explore selected work <ArrowUpRight size={18} aria-hidden="true" /></a><a href="mailto:viktoriya.lihvoinen@hotmail.com">Get in touch <ArrowUpRight size={18} aria-hidden="true" /></a></div>
      </div>
    </div>
  </section>
}
