import * as React from 'react'
import { Slot } from '@radix-ui/react-slot'
import { cva, type VariantProps } from 'class-variance-authority'
import { cn } from '@/lib/utils'

/** Botões no padrão do GitHub: cinza com borda por padrão, verde para a ação principal. */
const buttonVariants = cva(
  "inline-flex shrink-0 cursor-pointer items-center justify-center gap-2 whitespace-nowrap rounded-md border text-sm font-medium transition-colors outline-none disabled:pointer-events-none disabled:opacity-60 [&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*='size-'])]:size-4",
  {
    variants: {
      variant: {
        default:
          'border-black/15 bg-primary text-primary-foreground shadow-[0_1px_0_rgba(31,35,40,0.1)] hover:bg-primary-hover dark:border-white/10',
        destructive:
          'border-border bg-secondary text-destructive shadow-[0_1px_0_rgba(31,35,40,0.04)] hover:border-destructive hover:bg-destructive hover:text-white',
        outline:
          'border-border bg-secondary text-secondary-foreground shadow-[0_1px_0_rgba(31,35,40,0.04)] hover:bg-accent',
        secondary:
          'border-border bg-secondary text-secondary-foreground shadow-[0_1px_0_rgba(31,35,40,0.04)] hover:bg-accent',
        ghost: 'border-transparent text-muted-foreground hover:bg-accent hover:text-foreground',
        link: 'border-transparent text-link underline-offset-4 hover:underline',
      },
      size: {
        default: 'h-9 px-4 has-[>svg]:px-3 max-sm:h-10',
        sm: 'h-8 gap-1.5 px-3 text-[0.8125rem] has-[>svg]:px-2.5 max-sm:h-10',
        lg: 'h-10 px-5 has-[>svg]:px-4',
        icon: 'size-9',
      },
    },
    defaultVariants: {
      variant: 'default',
      size: 'default',
    },
  },
)

function Button({
  className,
  variant,
  size,
  asChild = false,
  type,
  ...props
}: React.ComponentProps<'button'> &
  VariantProps<typeof buttonVariants> & {
    asChild?: boolean
  }) {
  const Comp = asChild ? Slot : 'button'

  return (
    <Comp
      data-slot="button"
      className={cn(buttonVariants({ variant, size, className }))}
      type={asChild ? undefined : (type ?? 'button')}
      {...props}
    />
  )
}

export { Button, buttonVariants }
