import React, { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { MedicationRequest, MedicationResponse } from '@/types/api'
import { Plus, X, Loader2, Pill, AlertTriangle } from 'lucide-react'

interface MedicationFormProps {
  onAnalysisComplete: (results: MedicationResponse) => void
  isLoading: boolean
  setIsLoading: (loading: boolean) => void
}

export function MedicationForm({ onAnalysisComplete, isLoading, setIsLoading }: MedicationFormProps) {
  const [medications, setMedications] = useState<string[]>([''])
  const [allergies, setAllergies] = useState<string[]>([''])
  const [age, setAge] = useState<string>('')
  const [weight, setWeight] = useState<string>('')
  const [medicalConditions, setMedicalConditions] = useState<string[]>([''])

  const addMedication = () => {
    setMedications([...medications, ''])
  }

  const removeMedication = (index: number) => {
    if (medications.length > 1) {
      setMedications(medications.filter((_, i) => i !== index))
    }
  }

  const updateMedication = (index: number, value: string) => {
    const updated = [...medications]
    updated[index] = value
    setMedications(updated)
  }

  const addAllergy = () => {
    setAllergies([...allergies, ''])
  }

  const removeAllergy = (index: number) => {
    if (allergies.length > 1) {
      setAllergies(allergies.filter((_, i) => i !== index))
    }
  }

  const updateAllergy = (index: number, value: string) => {
    const updated = [...allergies]
    updated[index] = value
    setAllergies(updated)
  }

  const addMedicalCondition = () => {
    setMedicalConditions([...medicalConditions, ''])
  }

  const removeMedicalCondition = (index: number) => {
    if (medicalConditions.length > 1) {
      setMedicalConditions(medicalConditions.filter((_, i) => i !== index))
    }
  }

  const updateMedicalCondition = (index: number, value: string) => {
    const updated = [...medicalConditions]
    updated[index] = value
    setMedicalConditions(updated)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    const filteredMedications = medications.filter(med => med.trim() !== '')
    const filteredAllergies = allergies.filter(allergy => allergy.trim() !== '')
    const filteredConditions = medicalConditions.filter(condition => condition.trim() !== '')

    if (filteredMedications.length === 0) {
      alert('Please enter at least one medication')
      return
    }

    const requestData: MedicationRequest = {
      medications: filteredMedications,
      allergies: filteredAllergies,
      age: age ? parseInt(age) : undefined,
      weight: weight ? parseFloat(weight) : undefined,
      medical_conditions: filteredConditions.length > 0 ? filteredConditions : undefined
    }

    setIsLoading(true)
    
    try {
      const response = await fetch('http://localhost:8000/run', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestData),
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const result: MedicationResponse = await response.json()
      onAnalysisComplete(result)
    } catch (error) {
      console.error('Error during analysis:', error)
      alert('Failed to analyze medications. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Medications Section */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Pill className="h-5 w-5 text-blue-600" />
            Current Medications
          </CardTitle>
          <CardDescription>
            Enter all medications you are currently taking (brand names, generic names, or both)
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {medications.map((medication, index) => (
            <div key={index} className="flex gap-2">
              <Input
                placeholder={`Medication ${index + 1} (e.g., Lisinopril, Advil, etc.)`}
                value={medication}
                onChange={(e) => updateMedication(index, e.target.value)}
                className="flex-1"
              />
              {medications.length > 1 && (
                <Button
                  type="button"
                  variant="outline"
                  size="icon"
                  onClick={() => removeMedication(index)}
                >
                  <X className="h-4 w-4" />
                </Button>
              )}
            </div>
          ))}
          <Button
            type="button"
            variant="outline"
            onClick={addMedication}
            className="w-full"
          >
            <Plus className="h-4 w-4 mr-2" />
            Add Another Medication
          </Button>
        </CardContent>
      </Card>

      {/* Allergies Section */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <AlertTriangle className="h-5 w-5 text-red-600" />
            Known Allergies
          </CardTitle>
          <CardDescription>
            List any known drug allergies or sensitivities
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {allergies.map((allergy, index) => (
            <div key={index} className="flex gap-2">
              <Input
                placeholder={`Allergy ${index + 1} (e.g., Penicillin, Sulfa, etc.)`}
                value={allergy}
                onChange={(e) => updateAllergy(index, e.target.value)}
                className="flex-1"
              />
              {allergies.length > 1 && (
                <Button
                  type="button"
                  variant="outline"
                  size="icon"
                  onClick={() => removeAllergy(index)}
                >
                  <X className="h-4 w-4" />
                </Button>
              )}
            </div>
          ))}
          <Button
            type="button"
            variant="outline"
            onClick={addAllergy}
            className="w-full"
          >
            <Plus className="h-4 w-4 mr-2" />
            Add Another Allergy
          </Button>
        </CardContent>
      </Card>

      {/* Patient Information */}
      <Card>
        <CardHeader>
          <CardTitle>Patient Information (Optional)</CardTitle>
          <CardDescription>
            Additional information for more accurate analysis
          </CardDescription>
        </CardHeader>
        <CardContent className="grid md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium mb-1">Age</label>
            <Input
              type="number"
              placeholder="Age in years"
              value={age}
              onChange={(e) => setAge(e.target.value)}
              min="0"
              max="150"
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Weight (lbs)</label>
            <Input
              type="number"
              placeholder="Weight in pounds"
              value={weight}
              onChange={(e) => setWeight(e.target.value)}
              min="0"
              step="0.1"
            />
          </div>
        </CardContent>
      </Card>

      {/* Medical Conditions */}
      <Card>
        <CardHeader>
          <CardTitle>Medical Conditions (Optional)</CardTitle>
          <CardDescription>
            List any relevant medical conditions
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {medicalConditions.map((condition, index) => (
            <div key={index} className="flex gap-2">
              <Input
                placeholder={`Condition ${index + 1} (e.g., Hypertension, Diabetes, etc.)`}
                value={condition}
                onChange={(e) => updateMedicalCondition(index, e.target.value)}
                className="flex-1"
              />
              {medicalConditions.length > 1 && (
                <Button
                  type="button"
                  variant="outline"
                  size="icon"
                  onClick={() => removeMedicalCondition(index)}
                >
                  <X className="h-4 w-4" />
                </Button>
              )}
            </div>
          ))}
          <Button
            type="button"
            variant="outline"
            onClick={addMedicalCondition}
            className="w-full"
          >
            <Plus className="h-4 w-4 mr-2" />
            Add Medical Condition
          </Button>
        </CardContent>
      </Card>

      {/* Submit Button */}
      <Button
        type="submit"
        disabled={isLoading}
        className="w-full h-12 text-lg"
      >
        {isLoading ? (
          <>
            <Loader2 className="h-5 w-5 mr-2 animate-spin" />
            Analyzing Medications...
          </>
        ) : (
          'Analyze Medication Safety'
        )}
      </Button>
    </form>
  )
}