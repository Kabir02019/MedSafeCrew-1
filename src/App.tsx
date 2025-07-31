import React, { useState } from 'react'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { MedicationForm } from '@/components/MedicationForm'
import { AnalysisResults } from '@/components/AnalysisResults'
import { MedicationResponse } from '@/types/api'
import { Shield, Heart, DollarSign, AlertTriangle } from 'lucide-react'

function App() {
  const [analysisResults, setAnalysisResults] = useState<MedicationResponse | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [activeTab, setActiveTab] = useState('input')

  const handleAnalysisComplete = (results: MedicationResponse) => {
    setAnalysisResults(results)
    setActiveTab('results')
  }

  const handleNewAnalysis = () => {
    setAnalysisResults(null)
    setActiveTab('input')
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-4">
            <Shield className="h-8 w-8 text-blue-600" />
            <h1 className="text-4xl font-bold text-gray-900">MedSafe AI</h1>
          </div>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Advanced medication safety analysis with AI-powered drug interaction detection, 
            allergy screening, and insurance coverage optimization.
          </p>
        </div>

        {/* Feature Cards */}
        <div className="grid md:grid-cols-4 gap-4 mb-8">
          <Card className="text-center">
            <CardContent className="pt-6">
              <AlertTriangle className="h-8 w-8 text-orange-600 mx-auto mb-2" />
              <h3 className="font-semibold text-sm">Drug Interactions</h3>
              <p className="text-xs text-muted-foreground">Detect dangerous combinations</p>
            </CardContent>
          </Card>
          <Card className="text-center">
            <CardContent className="pt-6">
              <Heart className="h-8 w-8 text-red-600 mx-auto mb-2" />
              <h3 className="font-semibold text-sm">Allergy Screening</h3>
              <p className="text-xs text-muted-foreground">Cross-sensitivity analysis</p>
            </CardContent>
          </Card>
          <Card className="text-center">
            <CardContent className="pt-6">
              <DollarSign className="h-8 w-8 text-green-600 mx-auto mb-2" />
              <h3 className="font-semibold text-sm">Cost Analysis</h3>
              <p className="text-xs text-muted-foreground">Insurance & savings optimization</p>
            </CardContent>
          </Card>
          <Card className="text-center">
            <CardContent className="pt-6">
              <Shield className="h-8 w-8 text-blue-600 mx-auto mb-2" />
              <h3 className="font-semibold text-sm">Safe Alternatives</h3>
              <p className="text-xs text-muted-foreground">Safer medication options</p>
            </CardContent>
          </Card>
        </div>

        {/* Main Content */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="input">Medication Analysis</TabsTrigger>
            <TabsTrigger value="results" disabled={!analysisResults}>
              Results
            </TabsTrigger>
          </TabsList>

          <TabsContent value="input" className="mt-6">
            <Card>
              <CardHeader>
                <CardTitle>Enter Medication Information</CardTitle>
                <CardDescription>
                  Provide your current medications and known allergies for comprehensive safety analysis.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <MedicationForm 
                  onAnalysisComplete={handleAnalysisComplete}
                  isLoading={isLoading}
                  setIsLoading={setIsLoading}
                />
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="results" className="mt-6">
            {analysisResults && (
              <AnalysisResults 
                results={analysisResults}
                onNewAnalysis={handleNewAnalysis}
              />
            )}
          </TabsContent>
        </Tabs>

        {/* Footer */}
        <div className="text-center mt-12 text-sm text-gray-500">
          <p>
            MedSafe AI • Advanced Medication Safety Analysis • 
            <span className="text-red-600 font-medium"> Always consult healthcare professionals for medical decisions</span>
          </p>
        </div>
      </div>
    </div>
  )
}

export default App