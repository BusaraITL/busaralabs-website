"""Approved public copy only. All HTML is rendered by the static builder."""
LEGAL_NAME = "Busara Infrastructure and Technology Labs Limited"
DESCRIPTION = (
    LEGAL_NAME + " is a Kenyan infrastructure and technology company focused on digital infrastructure, technology solutions and proprietary product development.",
    "The company seeks to address evolving business and economic requirements through responsible engineering, research and the development of reliable, scalable and accessible technology.",
)
VISION = "To contribute to the development of reliable, accessible and sustainable economic and digital infrastructure, starting from Kenya, extending across Africa and reaching the rest of the world."
MISSION = "To develop, integrate and deliver infrastructure and technology solutions that enable businesses, individuals and institutions to participate effectively in an increasingly digital economy."
HEADLINE = "Building technology. Enabling possibilities."
INTRO = "A Kenyan infrastructure and technology company developing digital foundations, technology solutions and proprietary products for an increasingly connected economy."
GEOGRAPHY = ("Rooted in Kenya. Looking beyond borders.",
             "Busara Labs is established in Kenya, with a perspective shaped by the opportunities and requirements of African economies. Our ambition extends beyond geographical boundaries, recognising the importance of technology and infrastructure in supporting businesses and economic participation across different markets.")
INFRA = ("Infrastructure for a connected economy.",
         "Busara Labs focuses on infrastructure solutions that support reliable digital operations, with attention to security, accessibility, scalability and operational continuity.",
         "Our approach incorporates established infrastructure ecosystems and the progressive development of independent technical capabilities.")
AVAILABILITY = "Our services and products are introduced progressively in accordance with technical readiness, operational capacity and customer requirements. Individual service availability is communicated through our official channels."

SERVICES = {
    "cloud-hosting": (
        "Cloud hosting and infrastructure", "Market validation",
        "Where should your website or application run, and how would you move it without interrupting work?",
        "We are assessing demand for cloud hosting. You can request a quotation or discuss your requirements. Hosting packages are not yet available to order.",
        "Businesses launching a site or moving an application need to understand traffic, storage, data location and recovery requirements.",
        "Review the current environment, estimate computing and storage needs, identify dependencies and plan provisioning, migration and configuration.",
        "Capacity, hosting location, cost and migration windows depend on the workload and require confirmation."),
    "managed-it": (
        "Managed IT and technical services", "Available",
        "Which systems need regular attention, and who takes responsibility when something goes wrong?",
        "Contact us to discuss your systems and the support you need. We prepare an individual quotation based on the agreed scope. Work begins once you accept the quotation.",
        "Teams that rely on shared devices and applications need a clear record of who maintains them and how faults are handled.",
        "Identify critical systems, assess technical risks and define responsibilities for administration, configuration, maintenance and troubleshooting.",
        "Support hours, response times and system access require a separate agreement."),
    "software-development": (
        "Software development and integrations", "Limited availability",
        "What would you like to build, automate or connect?",
        "We assess each external project individually. If we have the technical capacity to take it on, we prepare a separate quotation based on the scope and timeline. Work begins only after agreement.",
        "Teams working across disconnected systems may need a business application, a web interface or a way to share records between tools.",
        "Map the workflow, assess existing interfaces and identify opportunities for API integrations and automation.",
        "Our work on Duka and Paamoja is separate from client projects. Access rights and the capabilities of existing systems determine what can be connected."),
    "domains-email": (
        "Domains and business email", "Market validation",
        "Who controls your web address, manages renewals and keeps email working when you change providers?",
        "We are assessing demand for domains and business email. You can request a domain quotation or discuss your requirements. Domain registration and mailbox orders remain closed.",
        "Organisations establishing a digital presence need to keep control of their domain, website records and email addresses.",
        "Identify registration requirements, domain ownership, DNS records, mailbox needs and related technical configuration.",
        "Domain availability, renewal terms and mailbox features require confirmation before any commitment."),
}
PRODUCTS = {
    "duka": ("Duka", "Technology for retail business operations.",
             "Duka is a business operations platform being developed to support retailers in managing products, inventory, transactions and operational records."),
    "paamoja": ("Paamoja", "One roof, infinite possibilities.",
                "Paamoja is a digital ecosystem being developed to support interconnected economic activities across commerce, business operations, logistics and related services."),
}
PRINCIPLES = [
    ("Reliability and security", "Consider what happens when a service stops, how work can continue and who has authority to restore it."),
    ("Privacy and accessibility", "Limit information requests to what the task requires. Design for people using different devices, input methods and connections."),
    ("Interoperability", "Plan how information moves between systems and how people can take their records with them when their needs change."),
    ("Responsible engineering", "Understand the problem before choosing a tool. Consider maintenance, accountability and long-term value alongside the immediate benefit."),
]
CHANNELS = {
    "general": ("General enquiries", "Questions about Busara Labs and its work."),
    "business": ("Business and service enquiries", "Tell us which service interests you and what you want to achieve. We assess each project separately and send quotations directly to you."),
    "infrastructure": ("Infrastructure enquiries", "Hosting, migration, continuity and application environments."),
    "product": ("Product enquiries", "Questions about Duka or Paamoja. Product enquiries do not create an account or reserve access."),
    "partnership": ("Partnership enquiries", "Proposals for collaboration or joint research."),
    "supplier": ("Supplier enquiries", "Goods and services relevant to the company. Please keep invoices and banking information out of general correspondence."),
    "data-protection": ("Data protection enquiries", "For rights requests and privacy complaints, contact compliance@busaralabs.com. Please do not include identity documents in your initial message."),
}
LEGAL = {
    "privacy": ("Privacy Notice", "This notice covers the restricted review website.",
        [("Access to this site", "Cloudflare Pages delivers this website. Cloudflare Access uses your email address and a login code to control access. Web requests also carry network and browser information."),
         ("Information you provide", "Service enquiry links open your email app. If you send a message, Busara Labs receives your email address and the details you include to assess and respond to your request. This site does not store the message. Website forms and surveys remain closed. Paamoja handles any expressions of interest on its own platform."),
         ("Your choices", "Artwork and menu interactions run in your browser. The site has no interaction analytics. Contact the company about access, correction, deletion or a complaint."),
         ("Review status", "Hosting logs, processor arrangements, transfers and retention periods require confirmation before general release.")]),
    "cookies": ("Cookie Notice", "The restricted preview uses Cloudflare Access to authenticate visitors.",
        [("Authentication", "Cloudflare Access uses a session cookie to remember an authorised sign-in. Blocking it may prevent access to the preview."),
         ("Website preferences", "The artwork responds locally to keyboard, touch and pointer input. Reloading resets the motion control. The website includes no advertising or analytics scripts.")]),
    "terms": ("Website Terms", "This website describes the company and its areas of work.",
        [("Use and ownership", "Use this information lawfully. Intellectual property remains with its respective owners."),
         ("Service descriptions", "Any project requires separate agreement on scope, price and delivery. Product descriptions do not grant access."),
         ("External websites", "External platforms have their own terms and privacy arrangements.")]),
    "disclaimer": ("Disclaimer", "Product plans may change. No service level or launch date is promised.",
        [("Availability", AVAILABILITY), ("Product development", "Duka and Paamoja are in development. Neither profile constitutes an offer of access.")]),
    "data-protection": ("Data Protection", LEGAL_NAME + " is registered as a data controller in Kenya.",
        [("Rights and complaints", "Use compliance@busaralabs.com for questions about your personal information, access, correction, deletion or a complaint. Describe the issue briefly. Avoid sending passwords, payment information or identity documents."),
         ("How to raise a concern", "Identify the activity you are asking about and the outcome you seek. You may also raise a complaint with the Office of the Data Protection Commissioner in Kenya.")]),
}
