import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatCurrency(amount: number): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(amount)
}

export function getSeverityColor(severity: string): string {
  switch (severity.toLowerCase()) {
    case 'mild':
    case 'low':
      return 'text-yellow-600 bg-yellow-50 border-yellow-200'
    case 'moderate':
      return 'text-orange-600 bg-orange-50 border-orange-200'
    case 'severe':
    case 'high':
      return 'text-red-600 bg-red-50 border-red-200'
    default:
      return 'text-gray-600 bg-gray-50 border-gray-200'
  }
}

export function getCostCategoryColor(category: string): string {
  switch (category.toLowerCase()) {
    case 'low':
      return 'text-green-600 bg-green-50 border-green-200'
    case 'moderate':
      return 'text-yellow-600 bg-yellow-50 border-yellow-200'
    case 'high':
      return 'text-red-600 bg-red-50 border-red-200'
    default:
      return 'text-gray-600 bg-gray-50 border-gray-200'
  }
}