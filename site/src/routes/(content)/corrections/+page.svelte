<script lang="ts">
	const email = import.meta.env.VITE_CONTACT_EMAIL as string | undefined;
</script>

<svelte:head>
	<title>Corrections · Water Atlas</title>
	<meta name="description" content="How to report an error on Water Atlas, and how corrections are handled." />
</svelte:head>

<h1>Report an error</h1>
<p>
	Water Atlas republishes federal records. Those records contain mistakes: a violation that was resolved but never
	updated, a wrong county, a population that is years out of date. We want to hear about them.
</p>

<h2>What to send</h2>
<ul>
	<li>The page address, or the utility’s EPA system ID (shown on every utility page).</li>
	<li>What is wrong, and what the correct information is.</li>
	<li>Something we can check: a state record, a utility notice, or a link.</li>
</ul>
{#if email}
	<p>Email <a href="mailto:{email}">{email}</a>.</p>
{:else}
	<p class="callout">A contact address will be published here when the site launches.</p>
{/if}

<h2>How corrections work</h2>
<ul>
	<li><b>If the error is ours</b> — a bad county match, a wrong calculation, misleading wording — we fix it and note it below.</li>
	<li><b>If the error is in the federal record</b>, we cannot edit it, and it will reappear at the next update. The lasting fix is for the utility or state agency to correct it with EPA. Where the evidence is clear, we add a note to the page in the meantime.</li>
	<li><b>Utilities</b> are welcome to send context. We do not remove accurate public records.</li>
</ul>

<h2>Corrections log</h2>
<p class="note">No corrections yet.</p>
