import React from 'react';

export const PrivacyPolicy: React.FC = () => (
  <main className="min-h-screen bg-[#100b18] px-5 py-12 text-white sm:px-8">
    <article className="mx-auto max-w-3xl">
      <a href="/" className="text-sm font-semibold text-violet-300 transition hover:text-white">← Back to PiDataForce</a>
      <p className="mt-10 text-xs font-bold uppercase tracking-[.2em] text-violet-300">PiDataForce</p>
      <h1 className="mt-3 text-4xl font-bold tracking-tight">Privacy Policy</h1>
      <p className="mt-4 text-sm text-violet-200/55">Effective date: December 21, 2026</p>
      <div className="mt-8 space-y-8 text-sm leading-7 text-violet-100/75">
        <section>
          <h2 className="text-lg font-semibold text-white">1. About this policy</h2>
          <p className="mt-2">This policy explains how PiDataForce handles information when you use the PiDataForce application. PiDataForce is a human-powered data-work platform that helps organizations coordinate projects and tasks and allows contributors to submit work for review.</p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-white">2. Information we handle</h2>
          <p className="mt-2">Depending on how you use the application, information handled may include:</p>
          <ul className="mt-2 list-disc space-y-2 pl-6">
            <li><strong className="text-white">Pi account information:</strong> your Pi username and the Pi account identifier made available through the Pi authentication process.</li>
            <li><strong className="text-white">Workspace information:</strong> organization and project names, organization membership and roles, and related records you create.</li>
            <li><strong className="text-white">Task and dataset information:</strong> task titles, descriptions, instructions, task settings, and dataset metadata entered into the application.</li>
            <li><strong className="text-white">Contribution information:</strong> task claims, submitted responses, review decisions, and related status information.</li>
            <li><strong className="text-white">Technical and session information:</strong> authentication/session tokens used to keep you signed in, plus information processed by the hosting and infrastructure services that deliver the application.</li>
          </ul>
          <p className="mt-3">The current application records dataset metadata; it does not currently provide dataset-file uploads. Do not submit passwords, private keys, seed phrases, or other secrets in task fields or submissions.</p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-white">3. How information is used</h2>
          <p className="mt-2">Information is used to authenticate users, provide access to the appropriate workspace, create and manage organizations and projects, publish and discover eligible tasks, record contributor submissions, support review workflows, maintain application security, and troubleshoot or improve the service.</p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-white">4. Pi authentication and third-party services</h2>
          <p className="mt-2">PiDataForce uses Pi Network authentication. When you choose to sign in, the Pi authentication service processes your sign-in request and provides account information needed by the application. Pi Network's own privacy terms also apply to its services.</p>
          <p className="mt-2">The application is delivered using third-party infrastructure, including Vercel for frontend hosting and Render for backend/database hosting. Those providers may process technical information as necessary to operate, secure, and maintain their services, under their respective privacy policies and terms.</p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-white">5. Sharing and disclosure</h2>
          <p className="mt-2">Information may be available to members of the organization or workspace to which it relates, according to the roles and access controls in the application. Task information and contributor submissions may be visible to the relevant task owner and authorized reviewers so that work can be managed and reviewed. Information may also be processed by the infrastructure providers described above, or disclosed where required by applicable law or to protect the security and integrity of the service.</p>
          <p className="mt-2">PiDataForce does not provide user information to advertisers for advertising purposes. We do not sell personal information.</p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-white">6. Storage, security, and retention</h2>
          <p className="mt-2">Application records are stored using the service's hosting and database infrastructure. Reasonable technical and organizational measures are used to protect information, but no internet service or storage system can be guaranteed to be completely secure.</p>
          <p className="mt-2">Information is kept for as long as it is needed to operate the application, maintain project and review records, address security or dispute issues, or meet applicable legal requirements. A fixed deletion schedule and self-service account deletion feature are not currently provided. Contact us to ask about access, correction, or deletion; requests may be subject to legal, security, operational, and backup limitations.</p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-white">7. Your choices and requests</h2>
          <p className="mt-2">You can stop using the application and sign out. You may contact us to ask what personal information is associated with your use or to request correction or deletion. We may need information to verify and respond to a request.</p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-white">8. Payments and rewards</h2>
          <p className="mt-2">Pi payments and contributor payouts are not currently enabled in PiDataForce. The application should not be treated as processing or distributing Pi rewards at this time. This policy will be updated if payment functionality is introduced.</p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-white">9. Children</h2>
          <p className="mt-2">PiDataForce is not designed for children under 13, and we do not knowingly seek to collect personal information from children under 13. If you believe a child has provided personal information, contact us.</p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-white">10. Changes to this policy</h2>
          <p className="mt-2">We may update this policy as the application changes or as required by law. The effective date at the top of this page indicates when this version took effect. Material changes will be reflected on this page.</p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-white">11. Contact</h2>
          <p className="mt-2">For privacy questions or requests, contact <a className="font-semibold text-violet-300 underline underline-offset-4 hover:text-white" href="mailto:samtexdigital@gmail.com">samtexdigital@gmail.com</a>.</p>
        </section>
      </div>
      <footer className="mt-12 border-t border-white/10 pt-6 text-xs text-violet-200/45">© {new Date().getFullYear()} PiDataForce</footer>
    </article>
  </main>
);

export default PrivacyPolicy;
