"""Long-form Doctrine. The copy and source decisions are paired in Doctrine.md."""

CHAPTERS = (
    ("foundation", "Purpose"),
    ("principles", "Legitimacy"),
    ("concepts", "Four concepts"),
    ("progress", "Progress"),
    ("method", "Six stages"),
    ("limits", "Commitments"),
    ("initiatives", "Initiatives"),
    ("questions", "Open questions"),
)

CONCEPTS = (
    ("Problem", "What can someone do only with difficulty, or cannot do at all? Name the person, the task and the constraint."),
    ("Understanding", "Ask why the constraint persists. Test the explanation with the people who experience it and look for evidence that would change it."),
    ("Institution", "Decide who has authority, what rules apply and who can put things right. Make those responsibilities enforceable."),
    ("Technology", "Choose tools that carry out those decisions. A technical feature can express a rule only after someone has decided what the rule should be."),
)

METHOD = (
    ("Observe", "Watch the work in context. Map the people, institutions and existing tools involved. Write down where the work breaks down and what happens next."),
    ("Listen", "Ask people on each side of the exchange to describe what happened. Interviews, workshops and conversations with specialists can change the question we thought we were asking."),
    ("Research", "Trace the causes of the difficulty and investigate earlier attempts to solve it. Compare accounts with quantitative evidence, identify patterns and formulate explanations that can be tested."),
    ("Validate", "Test those explanations with the people affected. Challenge the proposed direction in interviews or concept tests. Reject it if the evidence fails to support the underlying need."),
    ("Design the Institution", "Define the purpose, participants and relationships. Decide how people make decisions together, who keeps records and how someone can challenge an outcome. Check the design against the requirements for access and recourse."),
    ("Build What Can Be Trusted", "Translate the agreed rules into infrastructure, with safeguards and applicable obligations built in. Keep each engineering decision traceable to evidence. Pilot the system with the people it is intended to serve."),
)


def _strata():
    """Four original line families in elevation echo the homepage contour groups."""
    paths = []
    for family in range(4):
        for line in range(7):
            y = 52 + 66 * family + line * 4
            lift = 8 * family + 3 * line
            path = (
                f"M 0 {y} C 87 {y + 21 + lift}, 111 {y - 55}, 201 {y - 5} "
                f"S 307 {y + 28 - lift}, 381 {y - 6} S 458 {y - 3}, 526 {y + 4}"
            )
            paths.append(f'<path d="{path}" class="{"ridge" if line == 0 else "fold"}"/>')
    return (
        '<svg aria-hidden="true" focusable="false" viewBox="0 0 526 320" fill="none">'
        + "".join(paths) + "</svg>"
    )


def doctrine():
    contents = "".join(
        f'<a href="#{anchor}"><span aria-hidden="true">{i:02}</span>{name}</a>'
        for i, (anchor, name) in enumerate(CHAPTERS, 1)
    )
    concepts = "".join(
        f'<li><div>{title}</div><p>{text}</p></li>' for title, text in CONCEPTS
    )
    stages = "".join(
        f'<li><h3>{title}</h3><p>{text}</p></li>' for title, text in METHOD
    )
    return f"""
<div class="essay">
  <div class="essay-mast">
    <div class="wrap">
      <div>
        <p class="essay-label">Infrastructure for Trust</p>
        <h1 id="doctrine">The Busara Doctrine</h1>
        <p class="essay-claim">Every person's honest effort deserves a fair opportunity to succeed, regardless of circumstances they did not choose.</p>
      </div>
      {_strata()}
    </div>
  </div>
  <div class="wrap essay-layout">
    <nav aria-label="Doctrine contents">
      <p class="essay-label">In this document</p>
      {contents}
    </nav>
    <article aria-labelledby="doctrine">
      <section id="foundation">
        <p class="essay-label">01 / Purpose</p>
        <h2>What people are owed</h2>
        <p>Where a person was born, what they can afford and which systems already serve them should have no bearing on whether their effort gets a fair chance. The opening claim concerns what people are owed, whatever their capabilities.</p>
        <p>Our enduring purpose is to improve people's lives by building trustworthy systems that enable individuals, communities and institutions to flourish. Infrastructure is the means. People are the end.</p>
        <p>Infrastructure enables. An institution governs, stewards, and sustains. Busara Labs aspires to be an institution that remains accountable for what it builds long after the novelty of a product has worn off.</p>
      </section>
      <section id="principles">
        <p class="essay-label">02 / Legitimacy</p>
        <h2>When is a system worthy of trust?</h2>
        <p>People encounter the economy through markets, payment arrangements and delivery networks. They encounter technology through the tools and institutions that organise those exchanges. The quality of these systems shapes what people can do, however hard they work.</p>
        <p>Consider a sale completed or a courier paid for a delivery. Each is a small, real improvement in someone's life. The question for an institution is whether people can rely on that opportunity again, including when something goes wrong.</p>
        <dl>
          <dt>Real access</dt>
          <dd>Can the people who need the system actually use it? A service may be available in principle while its rules keep people from participating.</dd>
          <dt>Enforceable recourse</dt>
          <dd>If a system fails or someone acts in bad faith, the person harmed must have a way to challenge the outcome and obtain a remedy. The structure of the system must give them that power.</dd>
          <dt>Earned confidence</dt>
          <dd>Trust rests on repeated experience. People see that a system behaves as it claims and that a remedy works when it fails. An apology alone cannot establish that.</dd>
        </dl>
        <p class="essay-pull">We do not get to be trusted on gentler terms than we ask of our own products.</p>
      </section>
      <section id="concepts">
        <p class="essay-label">03 / Four concepts</p>
        <h2>Why technology comes last</h2>
        <p>A business owner may have to piece together an order, a payment and a delivery across disconnected systems. An exchange can stall because neither party knows who will resolve a dispute. A tool designed for another market may miss this local constraint entirely.</p>
        <p>The four layers of the Busara Core describe how each decision depends on the one beneath it. The problem sits closest to the centre. Technology is the outer expression of that work.</p>
        <ol class="essay-layers">{concepts}</ol>
      </section>
      <section id="progress">
        <p class="essay-label">04 / Progress</p>
        <h2>What changes for the person?</h2>
        <p>Consider a shop owner who stays open every hour yet reaches only those who happen to walk past. What could she do if the constraint were removed? That possibility is her unrealised potential.</p>
        <p>A structure gives her a way to participate through rules, infrastructure and a defined way to trade. Even an exceptionally well organised structure can fail the tests of access and recourse. It earns trust when both work consistently.</p>
        <p>Progress means she can now reliably do something that was previously out of reach. We judge success by whether more people have durable access to legitimate systems than they would have had without our work. Revenue, registrations and transactions alone cannot answer that question.</p>
        <p class="essay-pull">People → Potential → Structure → Trust → Progress</p>
        <p>We can also read this sequence backwards. If progress is absent, ask whether people trust the system. If trust is weak, examine its structure. If the structure falls short, return to the people involved. Did we understand what they could do and what stood in their way? Test these questions again as reliance on the system grows.</p>
      </section>
      <section id="method">
        <p class="essay-label">05 / Six stages</p>
        <h2>From observation to implementation</h2>
        <p>The four concepts explain the order of our decisions. The six stages below describe the work.</p>
        <p>Before beginning, ask whether the proposal could expand real access and provide enforceable recourse. Check the ethical commitments below and whether a platform would be proportionate. Record the decision and its reasons. If the proposal fails these tests, stop.</p>
        <ol class="essay-steps">{stages}</ol>
        <p>After a pilot, test what people actually experience, including whether a remedy works. Decide whether to continue, correct the design or stop. A system in use exposes mistakes and unexpected possibilities. Each finding takes us back to observation.</p>
      </section>
      <section id="limits">
        <p class="essay-label">06 / Commitments</p>
        <h2>What we will never build</h2>
        <p>Whatever the commercial incentive, Busara Labs will not knowingly build or continue to operate a system that does any of the following.</p>
        <ul>
          <li>Leaves the people it could harm without enforceable recourse.</li>
          <li>Depends on people lacking real alternatives instead of offering them something genuinely better.</li>
          <li>Profits from confusion it could resolve but chooses to leave in place.</li>
          <li>Reduces a person's power to walk away when it could have preserved that choice.</li>
        </ul>
        <p>Where there is genuine doubt about a proposal, it cannot proceed until that doubt is resolved.</p>
      </section>
      <section id="initiatives">
        <p class="essay-label">07 / Initiatives</p>
        <h2>Evidence for each initiative</h2>
        <p>Each initiative inherits the same principles. Each also needs its own public record of the problem, the people affected, the evidence gathered and the decisions that changed as a result. The record should show how the work developed through successive rounds of the method.</p>
        <p>Paamoja is a digital economic infrastructure initiative in development. The question for Paamoja is how people could trade across fragmented systems with a reliable way to resolve a dispute. The value of any proposed design still has to be demonstrated.</p>
      </section>
      <section id="questions">
        <p class="essay-label">08 / Open questions</p>
        <h2>What remains open</h2>
        <p>The Doctrine asks us to acknowledge the limits of what we know. Three questions remain unresolved.</p>
        <ul>
          <li>How should we weigh a small improvement for many people against a profound change for a few?</li>
          <li>How should we decide what counts as knowledge, and what must experience teach us before we can answer that question?</li>
          <li>How should our responsibilities change when an initiative becomes infrastructure that people depend on every day?</li>
        </ul>
        <a href="#doctrine">Return to the opening statement ↑</a>
      </section>
    </article>
  </div>
</div>"""
