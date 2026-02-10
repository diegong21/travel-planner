"use client"

import { cn } from "@/lib/utils"

interface InterestTagsProps {
  available: string[]
  selected: string[]
  onChange: (selected: string[]) => void
}

export function InterestTags({ available, selected, onChange }: InterestTagsProps) {
  function toggle(interest: string) {
    if (selected.includes(interest)) {
      onChange(selected.filter((s) => s !== interest))
    } else {
      onChange([...selected, interest])
    }
  }

  return (
    <div className="flex flex-wrap gap-2" role="group" aria-label="Select your interests">
      {available.map((interest) => {
        const isSelected = selected.includes(interest)
        return (
          <button
            key={interest}
            type="button"
            onClick={() => toggle(interest)}
            className={cn(
              "rounded-full px-4 py-2 text-sm font-medium transition-all border",
              isSelected
                ? "bg-primary text-primary-foreground border-primary"
                : "bg-card text-foreground border-border hover:border-primary/50"
            )}
            aria-pressed={isSelected}
          >
            {interest}
          </button>
        )
      })}
    </div>
  )
}
