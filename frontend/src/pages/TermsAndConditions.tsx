import React from 'react';

const sections = [
  {
    title: '1. Introduction',
    paragraphs: [
      'These Terms and Conditions (“Terms”) govern your access to and use of PiDataForce, including its website, application, and related features. PiDataForce is operated by Samtex Digital Technology.',
      'By accessing or using PiDataForce, you agree to these Terms. If you do not agree, do not use the platform.'
    ]
  },
  {
    title: '2. Eligibility and accounts',
    paragraphs: [
      'You must be legally permitted to use PiDataForce and any connected Pi Network services in your location. Where Pi authentication is required, you must use an account that you are authorized to access.',
      'You are responsible for activity carried out through your account and for keeping your devices and sign-in sessions secure. Never share your Pi Wallet passphrase, private keys, or other wallet credentials with PiDataForce or anyone claiming to represent it.'
    ]
  },
  {
    title: '3. Platform services and current limitations',
    paragraphs: [
      'PiDataForce is designed to help organizations coordinate projects and data-related tasks, and to let contributors claim tasks, submit work, and participate in review workflows. Supported task types may include data labeling, classification, validation, transcription, and similar data-preparation activities.',
      'The current application supports organization and project workspaces, dataset metadata records, task creation and publication, task claims, submissions, and review decisions.',
      'The current application does not support uploading dataset files. Dataset records currently contain metadata only. Pi payments and contributor payouts are not enabled. Any reward amount shown in a task is informational and is not a promise, debt, or guarantee of payment.'
    ]
  },
  {
    title: '4. Organizations and projects',
    paragraphs: [
      'If you create or manage an organization or project, you are responsible for the accuracy and lawfulness of the information you provide and for having authority to represent the organization.',
      'You must ensure that your project instructions and task materials comply with applicable law and do not infringe privacy, confidentiality, intellectual-property, or other rights.'
    ]
  },
  {
    title: '5. Tasks and contributor submissions',
    paragraphs: [
      'Contributors must follow task instructions, submit work honestly, and avoid plagiarism, fabricated results, manipulation, or other deceptive conduct. Organizations and authorized reviewers may assess submissions against the task requirements. Submission does not guarantee approval or acceptance.',
      'Do not submit confidential, sensitive, unlawful, or third-party material unless you have the rights and permissions needed to do so. Do not place passwords, wallet credentials, private keys, or seed phrases in task descriptions or submissions.'
    ]
  },
  {
    title: '6. Rewards and payments',
    paragraphs: [
      'PiDataForce does not currently process Pi payments or distribute contributor payouts. Displayed reward amounts must not be treated as earned, payable, or guaranteed Pi. Do not rely on a displayed amount as a promise of income.',
      'If payment functionality is introduced, it will be subject to additional terms, eligibility conditions, transaction procedures, and applicable legal requirements. No payment feature should be considered active unless it is expressly made available in the application.'
    ]
  },
  {
    title: '7. Acceptable use',
    paragraphs: [
      'You must not use PiDataForce for unlawful activity; impersonate another person or organization; harass or threaten others; submit fraudulent or harmful content; infringe intellectual-property or privacy rights; attempt unauthorized access; interfere with platform security or availability; introduce malware; or manipulate task, submission, or review activity.',
      'We may investigate suspected violations and take reasonable steps to protect users and the platform, including restricting or suspending access.'
    ]
  },
  {
    title: '8. User content and intellectual property',
    paragraphs: [
      'You retain any ownership rights you have in content you submit, subject to third-party rights and applicable law. You grant PiDataForce a limited, non-exclusive permission to host, store, display, and process submitted content only as reasonably necessary to operate the platform, provide its features, and support the relevant task and review workflows.',
      'You confirm that you have the rights and permissions needed to submit the content and grant this limited permission. PiDataForce names, branding, software, and platform materials are owned by or licensed to their respective rights holders and may not be copied or used in a misleading way.'
    ]
  },
  {
    title: '9. Privacy and data protection',
    paragraphs: [
      'Our handling of personal information is described in the PiDataForce Privacy Policy. Information may be visible to relevant organization members, task owners, and authorized reviewers according to the platform’s roles and access controls.',
      'Please do not submit information that is unnecessary for a task, including sensitive personal information or confidential data that you are not authorized to share.'
    ]
  },
  {
    title: '10. Pi Network and third-party services',
    paragraphs: [
      'PiDataForce may use Pi Network services for authentication and other supported ecosystem functionality. Your use of Pi Network services is also subject to the terms and policies applicable to those services.',
      'PiDataForce is an independently operated application of Samtex Digital Technology. It is not owned, operated, or endorsed by the Pi Core Team unless Pi Network expressly states otherwise. Third-party hosting and infrastructure services may also be used to deliver the platform.'
    ]
  },
  {
    title: '11. Availability and changes',
    paragraphs: [
      'We aim to keep PiDataForce available, but we do not guarantee uninterrupted, secure, or error-free operation. Features may be changed, suspended, or discontinued for maintenance, security, technical, legal, or operational reasons.',
      'We may update these Terms as the platform develops. The revised version will be posted on this page with an updated effective date. Where required by law, we will seek your consent to material changes.'
    ]
  },
  {
    title: '12. Suspension and termination',
    paragraphs: [
      'We may restrict, suspend, or terminate access where we reasonably believe that a user has breached these Terms, violated applicable law or third-party rights, engaged in fraud or abuse, or threatened platform or user security. You may stop using the platform at any time.'
    ]
  },
  {
    title: '13. Disclaimers',
    paragraphs: [
      'To the extent permitted by law, PiDataForce is provided on an “as is” and “as available” basis. We do not guarantee that the platform will always be available, that submissions will be accepted, that users will receive work or income, or that displayed reward amounts will be paid.',
      'Nothing in these Terms excludes a consumer right, warranty, or liability that cannot lawfully be excluded or limited.'
    ]
  },
  {
    title: '14. Limitation of liability',
    paragraphs: [
      'To the maximum extent permitted by applicable law, Samtex Digital Technology will not be liable for indirect, incidental, special, consequential, or punitive losses arising from or related to your use of, or inability to use, PiDataForce.',
      'This section does not exclude or limit liability that cannot lawfully be excluded or limited, including liability for fraud or other non-excludable conduct.'
    ]
  },
  {
    title: '15. Governing law and disputes',
    paragraphs: [
      'These Terms are subject to applicable laws. To the extent permitted by law, disputes relating to these Terms may be brought before the competent courts in Nigeria. This does not remove any mandatory consumer protections or legal rights that apply in your place of residence.'
    ]
  },
  {
    title: '16. Contact',
    paragraphs: [
      'For questions about these Terms, contact Samtex Digital Technology at samtexdigital@gmail.com.'
    ]
  }
];

export const TermsAndConditions: React.FC = () => (
  <main className="min-h-screen bg-[#100b18] px-5 py-12 text-white sm:px-8">
    <article className="mx-auto max-w-3xl">
      <a href="/" className="text-sm font-semibold text-violet-300 transition hover:text-white">← Back to PiDataForce</a>
      <p className="mt-10 text-xs font-bold uppercase tracking-[.2em] text-violet-300">PiDataForce</p>
      <h1 className="mt-3 text-4xl font-bold tracking-tight">Terms and Conditions</h1>
      <p className="mt-4 text-sm text-violet-200/55">Effective date: December 21, 2026</p>
      <p className="mt-7 text-sm leading-7 text-violet-100/75">These Terms explain the rules for using PiDataForce, a human-powered data-work platform operated by Samtex Digital Technology.</p>
      <div className="mt-8 space-y-8 text-sm leading-7 text-violet-100/75">
        {sections.map((section) => (
          <section key={section.title}>
            <h2 className="text-lg font-semibold text-white">{section.title}</h2>
            {section.paragraphs.map((paragraph) => <p className="mt-2" key={paragraph}>{paragraph}</p>)}
          </section>
        ))}
      </div>
      <nav aria-label="Legal pages" className="mt-12 flex flex-wrap gap-5 border-t border-white/10 pt-6 text-sm">
        <a className="font-semibold text-violet-300 underline underline-offset-4 hover:text-white" href="/privacy">Privacy Policy</a>
        <a className="font-semibold text-violet-300 underline underline-offset-4 hover:text-white" href="/terms">Terms and Conditions</a>
      </nav>
      <footer className="mt-6 text-xs text-violet-200/45">© {new Date().getFullYear()} PiDataForce · Samtex Digital Technology</footer>
    </article>
  </main>
);

export default TermsAndConditions;
