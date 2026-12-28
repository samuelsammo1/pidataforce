import React from 'react';

const sections = [
  {
    title: '1. Acceptance of these terms',
    paragraphs: [
      'These Terms and Conditions (“Terms”) govern your access to and use of PiDataForce, including its website, application, workspaces, marketplace, and related features. By accessing or using PiDataForce, you agree to these Terms. If you do not agree, do not use the service.',
    ],
  },
  {
    title: '2. About PiDataForce and current availability',
    paragraphs: [
      'PiDataForce is a human-powered data-work platform intended to help organizations coordinate data projects and tasks and allow contributors to submit work for review. Features may include organization workspaces, projects, dataset metadata, task publishing, marketplace discovery, submissions, and review workflows.',
      'The application is evolving and may be provided as a development or Testnet experience. Features may be incomplete, changed, suspended, or unavailable. At the time of this version, dataset-file uploads and Pi payments, reward settlement, and contributor payouts are not enabled. Any reward amount shown in a task or interface is not a promise that Pi will be paid.',
    ],
  },
  {
    title: '3. Pi Network sign-in and accounts',
    paragraphs: [
      'You may be required to authenticate using Pi Network. You are responsible for using an account you are authorized to use and for keeping your account and sign-in access secure. You must provide accurate information where requested and must not impersonate another person, create accounts for deceptive purposes, or attempt to bypass authentication or access controls.',
      'Your use of Pi Network services is also subject to the terms and policies applicable to Pi Network. PiDataForce does not control Pi Network and is not responsible for its services, availability, account decisions, or policies.',
    ],
  },
  {
    title: '4. Organizations and workspaces',
    paragraphs: [
      'Organization owners and authorized administrators are responsible for managing their organization, projects, task instructions, and member roles. You must only access workspaces and information for which you have permission. Organization owners and administrators should assign roles carefully and remove access when it is no longer appropriate.',
      'You must not use a workspace to misrepresent an organization, unlawfully expose another person’s information, or interfere with another organization’s work.',
    ],
  },
  {
    title: '5. Tasks, submissions, and review',
    paragraphs: [
      'If you create or publish a task, you are responsible for ensuring that its description, instructions, requirements, and any stated reward information are clear, lawful, and accurate. Do not publish tasks that require illegal conduct, violate another person’s rights, or request information you are not authorized to collect.',
      'If you claim or complete a task, you must submit genuine work that follows the task instructions. Do not fabricate results, copy another contributor’s work, manipulate reviews, submit automated or bulk responses where prohibited by the task, or claim work you did not perform. Submissions may be reviewed, approved, rejected, or returned for correction by authorized reviewers.',
      'PiDataForce may restrict, remove, or decline tasks and submissions that appear misleading, unsafe, unlawful, abusive, or inconsistent with these Terms.',
    ],
  },
  {
    title: '6. Data, privacy, and prohibited information',
    paragraphs: [
      'You may only submit, describe, or process data that you have the right and lawful authority to use. Do not upload or submit confidential business information, trade secrets, stolen material, personal data, sensitive personal information, credentials, private keys, Pi wallet passphrases, or other secrets unless the platform expressly supports that data and you have all required legal authority and safeguards.',
      'The current application records dataset metadata and does not currently provide dataset-file uploads. Do not place sensitive or confidential data in task titles, descriptions, instructions, metadata, or submissions.',
      'Our Privacy Policy explains the categories of information handled by the current application and how that information is used. It should be read together with these Terms.',
    ],
  },
  {
    title: '7. Pi rewards, payments, and transactions',
    paragraphs: [
      'Pi payments, reward settlement, and contributor payouts are currently disabled in PiDataForce. The platform does not currently hold, transfer, escrow, or distribute Pi on your behalf. A reward amount displayed in a task is informational only and does not create a payment obligation while payment functionality remains disabled.',
      'If payment features are introduced later, their availability, eligibility requirements, transaction process, fees (if any), and applicable conditions will be described before use and may require additional terms. Any future Pi transaction may also be subject to Pi Network rules, wallet requirements, network availability, and transaction finality. Never share your wallet passphrase or private keys with PiDataForce or another user.',
    ],
  },
  {
    title: '8. Intellectual property and permitted use',
    paragraphs: [
      'You retain rights that you hold in content you lawfully submit. You grant PiDataForce the limited permission necessary to host, display, transmit, and process that content to operate the relevant task, workspace, submission, and review features. You are responsible for ensuring that you have the rights and permissions needed to provide the content and grant this limited permission.',
      'PiDataForce and its branding, software, design, and platform materials are owned by or licensed to their respective rights holders. Except as permitted by law or expressly authorized, you may not copy, modify, distribute, reverse engineer, sell, or exploit those materials.',
    ],
  },
  {
    title: '9. Prohibited conduct',
    paragraphs: [
      'You must not: (a) break any applicable law or infringe intellectual-property, privacy, or other rights; (b) commit fraud, impersonation, collusion, or reward manipulation; (c) submit false, misleading, plagiarized, or malicious content; (d) probe, disrupt, overload, or gain unauthorized access to the platform, its accounts, APIs, or infrastructure; (e) distribute malware or harmful code; (f) scrape or collect information in a way that violates these Terms or applicable law; or (g) interfere with another user’s ability to use the service.',
    ],
  },
  {
    title: '10. Third-party services',
    paragraphs: [
      'PiDataForce may rely on third-party services, including Pi Network authentication and infrastructure or hosting providers. Those services are governed by their own terms and privacy policies. We do not control third-party services and are not responsible for their availability, acts, omissions, or policies.',
    ],
  },
  {
    title: '11. Suspension and termination',
    paragraphs: [
      'We may restrict, suspend, or terminate access where reasonably necessary to protect users, the platform, or third parties; investigate suspected abuse; comply with law; enforce these Terms; or address security or operational risks. Where reasonably practicable, we may provide notice, but urgent security or legal concerns may require immediate action.',
      'You may stop using PiDataForce at any time. Ending access does not remove obligations or liabilities that arose before termination or provisions that by their nature should continue.',
    ],
  },
  {
    title: '12. Availability and disclaimers',
    paragraphs: [
      'PiDataForce is provided on an “as is” and “as available” basis to the extent permitted by law. We do not guarantee uninterrupted access, error-free operation, the availability of any task, the accuracy or quality of user-submitted data, or that the platform will meet every user’s requirements. You are responsible for independently evaluating submissions and task results before relying on them.',
      'Nothing in these Terms excludes a warranty, right, or protection that cannot lawfully be excluded under applicable law.',
    ],
  },
  {
    title: '13. Limitation of liability',
    paragraphs: [
      'To the maximum extent permitted by applicable law, PiDataForce and its operators will not be liable for indirect, incidental, special, consequential, exemplary, or punitive loss, or for loss of profits, revenue, data, goodwill, or business opportunity arising from or related to your use of the service.',
      'To the extent liability cannot be excluded, it is limited to the minimum extent permitted by law. Nothing in these Terms limits liability where doing so would be unlawful, including any mandatory consumer rights or liability that cannot legally be restricted.',
    ],
  },
  {
    title: '14. Changes to the service or these Terms',
    paragraphs: [
      'We may modify the platform and these Terms as the service develops or to reflect legal, security, or operational changes. The effective date shown on this page identifies the current version. If you continue using PiDataForce after updated Terms become available, you agree to the updated Terms to the extent permitted by law. If you do not agree, stop using the service.',
    ],
  },
  {
    title: '15. Governing law and disputes',
    paragraphs: [
      'These Terms are subject to the applicable laws governing the operator of PiDataForce, without limiting any mandatory rights or protections that apply to you in your place of residence. If you have a concern or dispute, please contact us first so we can attempt to resolve it in good faith. Nothing in this section removes any right to bring a claim before a court or authority where applicable law gives you that right.',
    ],
  },
  {
    title: '16. Contact',
    paragraphs: [
      'For questions about these Terms, contact samtexdigital@gmail.com.',
    ],
  },
];

export const TermsAndConditions: React.FC = () => (
  <main className="min-h-screen bg-[#100b18] px-5 py-12 text-white sm:px-8">
    <article className="mx-auto max-w-3xl">
      <a href="/" className="text-sm font-semibold text-violet-300 transition hover:text-white">← Back to PiDataForce</a>
      <p className="mt-10 text-xs font-bold uppercase tracking-[.2em] text-violet-300">PiDataForce</p>
      <h1 className="mt-3 text-4xl font-bold tracking-tight">Terms and Conditions</h1>
      <p className="mt-4 text-sm text-violet-200/55">Effective date: December 24, 2026</p>
      <p className="mt-6 rounded-xl border border-violet-300/15 bg-violet-400/[.06] p-4 text-sm leading-7 text-violet-100/70">
        Please read these Terms carefully. PiDataForce is currently a developing Testnet experience; Pi payments, reward settlement, and contributor payouts are not enabled.
      </p>
      <div className="mt-8 space-y-8 text-sm leading-7 text-violet-100/75">
        {sections.map((section) => (
          <section key={section.title}>
            <h2 className="text-lg font-semibold text-white">{section.title}</h2>
            {section.paragraphs.map((paragraph) => <p key={paragraph} className="mt-2">{paragraph}</p>)}
          </section>
        ))}
      </div>
      <footer className="mt-12 flex flex-wrap gap-4 border-t border-white/10 pt-6 text-xs text-violet-200/45">
        <span>© {new Date().getFullYear()} PiDataForce</span>
        <a href="/privacy" className="text-violet-300 hover:text-white">Privacy Policy</a>
      </footer>
    </article>
  </main>
);

export default TermsAndConditions;
