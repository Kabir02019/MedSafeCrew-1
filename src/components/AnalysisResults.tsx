import React, { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { MedicationResponse } from '@/types/api'
import { 
  FileText, 
  RotateCcw, 
  AlertTriangle, 
  Heart, 
  DollarSign, 
  Shield,
  CheckCircle,
  XCircle,
  Info
} from 'lucide-react'

interface AnalysisResultsProps {
  results: MedicationResponse
  onNewAnalysis: () => void
}

export function AnalysisResults({ results, onNewAnalysis }: AnalysisResultsProps) {
  const [activeReport, setActiveReport] = useState<'patient' | 'technical'>('patient')

  const getStatusIcon = (status: string) => {
    switch (status.toLowerCase()) {
      case 'complete':
        return <CheckCircle className="h-5 w-5 text-green-600" />
      case 'error':
        return <XCircle className="h-5 w-5 text-red-600" />
      default:
        return <Info className="h-5 w-5 text-blue-600" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'complete':
        return 'text-green-600 bg-green-50 border-green-200'
      case 'error':
        return 'text-red-600 bg-red-50 border-red-200'
      default:
        return 'text-blue-600 bg-blue-50 border-blue-200'
    }
  }

  const formatReport = (report: string) => {
    // Split report into sections and format for better readability
    const sections = report.split('\n\n').filter(section => section.trim())
    
    return sections.map((section, index) => {
      const lines = section.split('\n')
      const title = lines[0]
      const content = lines.slice(1)
      
      // Check if this looks like a heading (all caps, contains keywords)
      const isHeading = title.includes('ANALYSIS') || title.includes('REPORT') || 
                       title.includes('SUMMARY') || title.includes('RECOMMENDATIONS') ||
                       title.includes('INTERACTIONS') || title.includes('ALTERNATIVES') ||
                       title.includes('COVERAGE') || title.includes('COSTS')
      
      if (isHeading) {
        return (
          <div key={index} className="mb-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-3 flex items-center gap-2">
              {title.includes('INTERACTIONS') && <AlertTriangle className="h-5 w-5 text-orange-600" />}
              {title.includes('ALTERNATIVES') && <Shield className="h-5 w-5 text-blue-600" />}
              {title.includes('COVERAGE') && <Heart className="h-5 w-5 text-purple-600" />}
              {title.includes('COSTS') && <DollarSign className="h-5 w-5 text-green-600" />}
              {title}
            </h3>
            <div className="pl-4 space-y-2">
              {content.map((line, lineIndex) => (
                <p key={lineIndex} className="text-gray-700 leading-relaxed">
                  {line}
                </p>
              ))}
            </div>
          </div>
        )
      }
      
      return (
        <div key={index} className="mb-4">
          <p className="text-gray-700 leading-relaxed">{section}</p>
        </div>
      )
    })
  }

  return (
    <div className="space-y-6">
      {/* Header with Status */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              {getStatusIcon(results.status)}
              <div>
                <CardTitle>Analysis Results</CardTitle>
                <CardDescription>Session ID: {results.session_id}</CardDescription>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <span className={`px-3 py-1 rounded-full text-sm font-medium border ${getStatusColor(results.status)}`}>
                {results.status.charAt(0).toUpperCase() + results.status.slice(1)}
              </span>
            </div>
          </div>
        </CardHeader>
      </Card>

      {/* Report Tabs */}
      <Tabs value={activeReport} onValueChange={(value) => setActiveReport(value as 'patient' | 'technical')}>
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="patient" className="flex items-center gap-2">
            <Heart className="h-4 w-4" />
            Patient Report
          </TabsTrigger>
          <TabsTrigger value="technical" className="flex items-center gap-2">
            <FileText className="h-4 w-4" />
            Technical Report
          </TabsTrigger>
        </TabsList>

        <TabsContent value="patient" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Heart className="h-5 w-5 text-red-600" />
                Patient-Friendly Report
              </CardTitle>
              <CardDescription>
                Easy-to-understand analysis of your medication safety
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="prose max-w-none">
                {results.status === 'error' ? (
                  <div className="text-red-600 bg-red-50 p-4 rounded-lg border border-red-200">
                    <h4 className="font-semibold mb-2">Analysis Error</h4>
                    <p>{results.report}</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {formatReport(results.report)}
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="technical" className="mt-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <FileText className="h-5 w-5 text-blue-600" />
                Technical Report
              </CardTitle>
              <CardDescription>
                Detailed technical analysis for healthcare professionals
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="prose max-w-none">
                {results.status === 'error' ? (
                  <div className="text-red-600 bg-red-50 p-4 rounded-lg border border-red-200">
                    <h4 className="font-semibold mb-2">Technical Error Details</h4>
                    <pre className="whitespace-pre-wrap text-sm">{results.techReport}</pre>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {formatReport(results.techReport)}
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Action Buttons */}
      <div className="flex gap-4 justify-center">
        <Button onClick={onNewAnalysis} variant="outline" className="flex items-center gap-2">
          <RotateCcw className="h-4 w-4" />
          Analyze New Medications
        </Button>
        
        <Button 
          onClick={() => window.print()} 
          variant="outline"
          className="flex items-center gap-2"
        >
          <FileText className="h-4 w-4" />
          Print Report
        </Button>
      </div>

      {/* Important Disclaimer */}
      <Card className="border-orange-200 bg-orange-50">
        <CardContent className="pt-6">
          <div className="flex gap-3">
            <AlertTriangle className="h-5 w-5 text-orange-600 mt-0.5 flex-shrink-0" />
            <div className="text-sm text-orange-800">
              <p className="font-semibold mb-1">Important Medical Disclaimer</p>
              <p>
                This analysis is for informational purposes only and should not replace professional medical advice. 
                Always consult with your healthcare provider or pharmacist before making any changes to your medications. 
                If you experience any adverse reactions, seek immediate medical attention.
              </p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}