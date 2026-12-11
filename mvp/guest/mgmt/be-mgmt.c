// SPDX-License-Identifier: GPL-2.0-only
/*
 * Copyright (C) 2026 James Morris <jamorris@linux.microsoft.com>
 *
 * Purpose: the MVP guests' management call (planning/mvp-m2-plan.md, Q2,
 *          Q3, Q20, and Guest software): a misc character device,
 *          /dev/be-mgmt at the fixed minor BE_MGMT_MINOR, whose ioctl
 *          BE_MGMT_IOC_CALL makes one call of the Beryllium management
 *          SBI extension with the caller's FID and target and hands back
 *          the call's SBI error code (a0). The init (guest/mvp-init.c)
 *          loads it with finit_module and keeps its own copy of this ABI;
 *          both pin the ioctl number, 0xc0184242. In the plain guest alone
 *          four more: BE_MGMT_IOC_WRITE, M15's test write, 0xc0204243; and
 *          M18's test reset, call of the extension, and doorbell's log,
 *          BE_MGMT_IOC_RESET, BE_MGMT_IOC_FUNCTION, and BE_MGMT_IOC_TAKEN
 *          (below), each pinned likewise by guest/mvp-io.c.
 * Trust:   untrusted guest kernel code: hart 0 decides every call that
 *          crosses to it against the sealed records, and the monitor
 *          checks every console write's buffer against the VS domain's
 *          window; the take and a system reset's refusals are answered
 *          on the caller's own hart; this module only makes the ecalls,
 *          and logs its doorbell's takes.
 * Scope:   the MVP line (M2; the test write M15's; the test reset, the
 *          call, and the doorbell M18's): a test input built out of tree
 *          against the pinned Linux v7.2 by tools/build-guest.sh, never
 *          part of the Beryllium image. Alone of the repository's files it
 *          is GPL-2.0-only (Q20): it is linked into the GPL-2.0-only guest
 *          kernel and calls its exported __sbi_ecall.
 */

#define pr_fmt(fmt) KBUILD_MODNAME ": " fmt

#include <linux/build_bug.h>
#include <linux/fs.h>
#include <linux/limits.h>
#include <linux/miscdevice.h>
#include <linux/module.h>
#include <linux/types.h>
#include <linux/uaccess.h>
#include <asm/sbi.h>

/*
 * The extension (Q3), and the minor: the first of those reserved for local
 * use (Documentation/admin-guide/devices.txt, 243-254).
 */
#define BE_MGMT_EID		0x08004245
#define BE_MGMT_MINOR		243

/* One call: the FID and the target in, the SBI error code out. */
struct be_mgmt_call {
	__u64 fid;
	__u64 target;
	__s64 result;
};

#define BE_MGMT_IOC_CALL	_IOWR('B', 0x42, struct be_mgmt_call)

static_assert(BE_MGMT_IOC_CALL == 0xc0184242);

/*
 * beryllium-cheri: in CHERI Alliance Linux's purecap user ABI an ioctl's
 * argument is a user capability, user_uintptr_t, which the cast below
 * keeps whole.
 */
#ifdef CONFIG_CHERI_PURECAP_UABI
typedef user_uintptr_t be_mgmt_arg_t;
#else
typedef unsigned long be_mgmt_arg_t;
#endif

static long be_mgmt_ioctl(struct file *file, unsigned int cmd,
			  be_mgmt_arg_t arg)
{
	void __user *user = (void __user *)arg;
	struct be_mgmt_call call;
	struct sbiret ret;

	if (cmd != BE_MGMT_IOC_CALL)
		return -ENOTTY;
	if (copy_from_user(&call, user, sizeof(call)))
		return -EFAULT;
	/* An SBI FID is a signed 32-bit integer: none becomes another. */
	if (call.fid > INT_MAX)
		return -EINVAL;
	ret = sbi_ecall(BE_MGMT_EID, (int)call.fid, call.target, 0, 0, 0, 0, 0);
	call.result = ret.error;
	if (copy_to_user(user, &call, sizeof(call)))
		return -EFAULT;
	return 0;
}

#ifdef CONFIG_CHERI_PURECAP_UABI
#define BE_MGMT_IOCTL		be_mgmt_ioctl
#else
/*
 * M15's test write (planning/mvp-m15-design.md, 5.2 item 7), in the plain
 * guest alone, so that the CHERI guest's build compiles exactly what it
 * did: one SBI DBCN console write of the caller's byte count from the
 * caller's guest-physical address, where the kernel's own console writes
 * only from a buffer of its choosing; the call's SBI error (a0) and value
 * (a1, the bytes written) handed back. The I/O service's raw form (alt in
 * guest/mvp-io.c) aims it at the page that its device's Reads rewrite, so
 * that the monitor copies a buffer that changes under the copy.
 */
struct be_mgmt_write {
	__u64 gpa;
	__u64 bytes;
	__s64 error;
	__u64 value;
};

#define BE_MGMT_IOC_WRITE	_IOWR('B', 0x43, struct be_mgmt_write)

static_assert(BE_MGMT_IOC_WRITE == 0xc0204243);

/*
 * M18's test reset (planning/mvp-m18-design.md, 4.4, the self-reboot's
 * table), in the plain guest alone, as the test write is: one SBI system
 * reset with the caller's type and reason, unchecked, for the calls that
 * the guests' Linux never makes (a reason of failure; a type or a reason
 * out of range); the call's SBI error (a0) handed back if it returns.
 * guest/mvp-io.c pins it likewise, 0xc0184245.
 */
struct be_mgmt_reset {
	__u64 type;
	__u64 reason;
	__s64 error;
};

#define BE_MGMT_IOC_RESET	_IOWR('B', 0x45, struct be_mgmt_reset)

static_assert(BE_MGMT_IOC_RESET == 0xc0184245);

static long be_mgmt_reset_ioctl(void __user *user)
{
	struct be_mgmt_reset request;
	struct sbiret ret;

	if (copy_from_user(&request, user, sizeof(request)))
		return -EFAULT;
	ret = sbi_ecall(SBI_EXT_SRST, SBI_EXT_SRST_RESET, request.type,
			request.reason, 0, 0, 0, 0);
	request.error = ret.error;
	if (copy_to_user(user, &request, sizeof(request)))
		return -EFAULT;
	return 0;
}

/*
 * M18's doorbell (planning/mvp-m18-design.md, 4.7, the guest's side), in
 * the plain guest alone, its headers here so that the CHERI guest's build
 * reads none of them: the VS software interrupt, hwirq 1 of the CPU's
 * interrupt controller, which this guest's kernel, built for one hart,
 * uses for nothing else, mapped as a per-CPU interrupt at the run's first
 * take (function 5), never at load, so that no other scenario runs
 * anything new. The handler clears sip.SSIP, as
 * arch/riscv/kernel/sbi-ipi.c does, and, while the log has room, takes
 * the word (function 5) and logs the take: the time CSR and sip at its
 * entry, and the call's error and value. With the log full it takes
 * nothing, and the bits wait in the word for a later take. It prints
 * nothing: a line of its own could split a program's line.
 * BE_MGMT_IOC_TAKEN hands the program the oldest record not yet read,
 * each once, or -EAGAIN; guest/mvp-io.c pins it likewise, 0x80284246.
 */
#include <linux/interrupt.h>
#include <linux/irqdomain.h>
#include <linux/percpu.h>
#include <asm/csr.h>
#include <asm/irq.h>

struct be_mgmt_taken {
	__u64 seq;
	__u64 time;
	__u64 sip;
	__s64 error;
	__u64 value;
};

#define BE_MGMT_IOC_TAKEN	_IOR('B', 0x46, struct be_mgmt_taken)
#define BE_MGMT_TAKE		5
#define BE_MGMT_LOG		64

static_assert(BE_MGMT_IOC_TAKEN == 0x80284246);

static struct be_mgmt_taken be_mgmt_log[BE_MGMT_LOG];
static unsigned long be_mgmt_logged, be_mgmt_read;
static unsigned int be_mgmt_doorbell_irq;
static DEFINE_PER_CPU(int, be_mgmt_doorbell_id);

static irqreturn_t be_mgmt_doorbell(int irq, void *cookie)
{
	unsigned long time = csr_read(CSR_TIME), sip = csr_read(CSR_IP);
	struct be_mgmt_taken *taken;
	struct sbiret ret;

	csr_clear(CSR_IP, IE_SIE);
	if (be_mgmt_logged - be_mgmt_read == BE_MGMT_LOG)
		return IRQ_HANDLED;
	ret = sbi_ecall(BE_MGMT_EID, BE_MGMT_TAKE, 0, 0, 0, 0, 0, 0);
	taken = &be_mgmt_log[be_mgmt_logged % BE_MGMT_LOG];
	taken->seq = be_mgmt_logged + 1;
	taken->time = time;
	taken->sip = sip;
	taken->error = ret.error;
	taken->value = ret.value;
	++be_mgmt_logged;
	return IRQ_HANDLED;
}

/* The doorbell's interrupt, mapped, requested, and enabled, once a load. */
static int be_mgmt_doorbell_setup(void)
{
	struct irq_domain *intc;
	unsigned int irq;
	int error;

	if (be_mgmt_doorbell_irq != 0)
		return 0;
	intc = irq_find_matching_fwnode(riscv_get_intc_hwnode(),
					DOMAIN_BUS_ANY);
	if (intc == NULL)
		return -ENODEV;
	irq = irq_create_mapping(intc, RV_IRQ_SOFT);
	if (irq == 0)
		return -ENXIO;
	error = request_percpu_irq(irq, be_mgmt_doorbell, "be-mgmt",
				   &be_mgmt_doorbell_id);
	if (error)
		return error;
	enable_percpu_irq(irq, IRQ_TYPE_NONE);
	be_mgmt_doorbell_irq = irq;
	return 0;
}

static long be_mgmt_taken_ioctl(void __user *user)
{
	struct be_mgmt_taken taken;
	unsigned long flags;

	local_irq_save(flags);
	if (be_mgmt_read == be_mgmt_logged) {
		local_irq_restore(flags);
		return -EAGAIN;
	}
	taken = be_mgmt_log[be_mgmt_read++ % BE_MGMT_LOG];
	local_irq_restore(flags);
	if (copy_to_user(user, &taken, sizeof(taken)))
		return -EFAULT;
	return 0;
}

/*
 * M18's call of the management extension (planning/mvp-m18-design.md,
 * 4.4, the guest's interface), in the plain guest alone, as the test write
 * is: one call of a function with the caller's target and bits, the call's
 * SBI error (a0) and value (a1) handed back. A function above
 * BE_MGMT_FUNCTIONS (5, take), bits for any function but notify (4), or a
 * target for take, is refused before any call (-EINVAL); the target is
 * otherwise passed whole, so that a call can name a target that is
 * no VS domain. Take first sets up the doorbell, whose failure is the
 * ioctl's, with no call made. guest/mvp-io.c pins it likewise, 0xc0284244.
 */
struct be_mgmt_function {
	__u64 function;
	__u64 target;
	__u64 bits;
	__s64 error;
	__u64 value;
};

#define BE_MGMT_IOC_FUNCTION	_IOWR('B', 0x44, struct be_mgmt_function)
#define BE_MGMT_NOTIFY		4
#define BE_MGMT_FUNCTIONS	5

static_assert(BE_MGMT_IOC_FUNCTION == 0xc0284244);

static long be_mgmt_function_ioctl(void __user *user)
{
	struct be_mgmt_function call;
	struct sbiret ret;
	int error;

	if (copy_from_user(&call, user, sizeof(call)))
		return -EFAULT;
	if (call.function > BE_MGMT_FUNCTIONS ||
	    (call.bits != 0 && call.function != BE_MGMT_NOTIFY) ||
	    (call.target != 0 && call.function == BE_MGMT_TAKE))
		return -EINVAL;
	if (call.function == BE_MGMT_TAKE) {
		error = be_mgmt_doorbell_setup();
		if (error)
			return error;
	}
	ret = sbi_ecall(BE_MGMT_EID, (int)call.function, call.target,
			call.bits, 0, 0, 0, 0);
	call.error = ret.error;
	call.value = ret.value;
	if (copy_to_user(user, &call, sizeof(call)))
		return -EFAULT;
	return 0;
}

static long be_mgmt_test_ioctl(struct file *file, unsigned int cmd,
			       be_mgmt_arg_t arg)
{
	void __user *user = (void __user *)arg;
	struct be_mgmt_write request;
	struct sbiret ret;

	if (cmd == BE_MGMT_IOC_FUNCTION)
		return be_mgmt_function_ioctl(user);
	if (cmd == BE_MGMT_IOC_TAKEN)
		return be_mgmt_taken_ioctl(user);
	if (cmd == BE_MGMT_IOC_RESET)
		return be_mgmt_reset_ioctl(user);
	if (cmd != BE_MGMT_IOC_WRITE)
		return be_mgmt_ioctl(file, cmd, arg);
	if (copy_from_user(&request, user, sizeof(request)))
		return -EFAULT;
	ret = sbi_ecall(SBI_EXT_DBCN, SBI_EXT_DBCN_CONSOLE_WRITE,
			request.bytes, request.gpa, 0, 0, 0, 0);
	request.error = ret.error;
	request.value = ret.value;
	if (copy_to_user(user, &request, sizeof(request)))
		return -EFAULT;
	return 0;
}

#define BE_MGMT_IOCTL		be_mgmt_test_ioctl
#endif

static const struct file_operations be_mgmt_fops = {
	.owner		= THIS_MODULE,
	.unlocked_ioctl	= BE_MGMT_IOCTL,
};

static struct miscdevice be_mgmt_device = {
	.minor	= BE_MGMT_MINOR,
	.name	= "be-mgmt",
	.fops	= &be_mgmt_fops,
};

static int __init be_mgmt_init(void)
{
	int error = misc_register(&be_mgmt_device);

	if (error)
		pr_err("misc minor %d: error %d\n", BE_MGMT_MINOR, error);
	return error;
}

static void __exit be_mgmt_exit(void)
{
	misc_deregister(&be_mgmt_device);
}

module_init(be_mgmt_init);
module_exit(be_mgmt_exit);

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Beryllium MVP guest management call");
MODULE_AUTHOR("James Morris <jamorris@linux.microsoft.com>");
