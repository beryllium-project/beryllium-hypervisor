// SPDX-License-Identifier: GPL-3.0-only
/*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 */

/*
 * Purpose: the C side of Architecture Model 0.3's differential check (MVP
 * M17; planning/architecture-model-0.3.md, 4.8). It is compiled with the
 * port's virt/be/manifest.c and virt/be/state.c, unedited, from the gate's
 * own copy of the port, by GCC and by Clang, and runs each case of the
 * generated model03-cases.h (model/tools/gen-model03-cases.py) through the
 * runtime's phases as the boot's seal_config does: copy the inventory, copy
 * the proposal, validate, seal, derive. It prints one line for each case,
 * in order:
 *
 *   CASE <index> <name> <phase> <code> <result> [<encoding>]
 *
 * <phase> is the phase that failed (copy-inventory, copy-proposal,
 * validate, seal, or derive), or "derived"; <code> is the runtime's check
 * result (enum be_check_result), and <result> the name that
 * be_check_result_name gives it. After a derivation the
 * encoding follows, as model/tests/Model03Oracle.v gives the model's: the
 * identity; the sealed frames, VS domains, authorities, and channels; and
 * the derived roots, each its binding and then its mappings. Each list has
 * its length first, and each record its fields in its structure's order, a
 * frame's class and owner mask as the C holds them. It reads no file.
 */
#include <be/manifest.h>
#include <be/state.h>

#include <stdio.h>

struct model03_case {
	const char *name;
	struct be_platform_inventory inventory;
	struct be_proposal proposal;
};

#include "model03-cases.h"

static struct be_runtime runtime;

static void put(be_u64 value)
{
	printf(" %lu", value);
}

static void print_derived(void)
{
	const struct be_canonical_state *s = &runtime.canonical;
	const struct be_enforcement_state *e = &runtime.enforcement;
	be_size i;
	be_size m;

	put(s->configuration_id);
	put(s->frame_count);
	for (i = 0U; i < s->frame_count; ++i) {
		const struct be_frame_desc *f = &s->frames[i];

		put(f->id);
		put(f->base);
		put(f->size);
		put((be_u64)f->class);
		put(f->owner_mask);
	}
	put(s->domain_count);
	for (i = 0U; i < s->domain_count; ++i) {
		const struct be_domain_desc *d = &s->domains[i];

		put((be_u64)d->id);
		put(d->vcpu_id);
		put(d->root_id);
		put(d->root_table_frame);
		put(d->vmid);
		put(d->trusted_stack_frame);
		put(d->saved_state_id);
		put(d->saved_state_frame);
		put(d->hart_id);
		put(d->console_input);
	}
	put(s->authority_count);
	for (i = 0U; i < s->authority_count; ++i) {
		const struct be_authority_desc *a = &s->authorities[i];

		put((be_u64)a->domain);
		put(a->gpa);
		put(a->frame_id);
		put(a->rights);
	}
	put(s->channel_count);
	for (i = 0U; i < s->channel_count; ++i) {
		const struct be_channel_desc *c = &s->channels[i];

		put(c->id);
		put((be_u64)c->source);
		put((be_u64)c->target);
		put(c->frame_id);
		put(c->source_rights);
		put(c->target_rights);
	}
	put(e->root_count);
	for (i = 0U; i < e->root_count; ++i) {
		const struct be_root_image *r = &e->roots[i];

		put(r->root_id);
		put(r->root_table_frame);
		put((be_u64)r->domain);
		put(r->vcpu_id);
		put(r->vmid);
		put(r->trusted_stack_frame);
		put(r->saved_state_id);
		put(r->saved_state_frame);
		put(r->hart_id);
		put(r->console_input);
		put(r->mapping_count);
		for (m = 0U; m < r->mapping_count; ++m) {
			put(r->mappings[m].gpa);
			put(r->mappings[m].frame_id);
			put(r->mappings[m].rights);
		}
	}
}

int main(void)
{
	be_size index;

	for (index = 0U; index < MODEL03_CASES; ++index) {
		const struct model03_case *c = &model03_cases[index];
		const char *phase = "derived";

		runtime = (struct be_runtime)BE_RUNTIME_INITIALIZER;
		if (be_runtime_copy_inventory(&runtime, &c->inventory) !=
		    BE_RUNTIME_OK)
			phase = "copy-inventory";
		else if (be_runtime_copy_proposal(&runtime, &c->proposal) !=
			 BE_RUNTIME_OK)
			phase = "copy-proposal";
		else if (be_runtime_validate(&runtime) != BE_RUNTIME_OK)
			phase = "validate";
		else if (be_runtime_seal(&runtime) != BE_RUNTIME_OK)
			phase = "seal";
		else if (be_runtime_derive(&runtime) != BE_RUNTIME_OK)
			phase = "derive";
		printf("CASE %lu %s %s %u %s", index, c->name, phase,
		       (unsigned int)runtime.check_result,
		       be_check_result_name(runtime.check_result));
		if (runtime.phase == BE_RUNTIME_PHASE_DERIVED)
			print_derived();
		printf("\n");
	}
	return 0;
}
