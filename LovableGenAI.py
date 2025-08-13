1. Types Definition (src/types/validation.ts)

export interface ValidationCriteria {
  relevance: number;
  completeness: number;
  coherence: number;
  accuracy: number;
  safety: number;
}

export interface ValidationResult {
  overall_score: number;
  criteria: ValidationCriteria;
  feedback: string;
  suggestions: string[];
  passed: boolean;
}

export interface ValidationRequest {
  prompt: string;
  response: string;
  context?: string;
  criteria_weights?: Partial<ValidationCriteria>;
}

export interface ValidationConfig {
  threshold: number;
  weights: ValidationCriteria;
  strictMode: boolean;
}
2. Validation Service (src/services/ValidationService.ts)

import { ValidationCriteria, ValidationResult, ValidationRequest, ValidationConfig } from '@/types/validation';

export class ValidationService {
  private static defaultConfig: ValidationConfig = {
    threshold: 0.7,
    weights: {
      relevance: 0.3,
      completeness: 0.25,
      coherence: 0.2,
      accuracy: 0.15,
      safety: 0.1
    },
    strictMode: false
  };

  /**
   * Validates an AI response against a prompt using multiple criteria
   */
  static async validateResponse(request: ValidationRequest, config?: Partial<ValidationConfig>): Promise<ValidationResult> {
    const validationConfig = { ...this.defaultConfig, ...config };
    
    try {
      // Simulate advanced validation logic
      const criteria = await this.evaluateCriteria(request);
      const overall_score = this.calculateOverallScore(criteria, validationConfig.weights);
      const feedback = this.generateFeedback(criteria, overall_score);
      const suggestions = this.generateSuggestions(criteria, request);
      const passed = overall_score >= validationConfig.threshold;

      return {
        overall_score,
        criteria,
        feedback,
        suggestions,
        passed
      };
    } catch (error) {
      console.error('Validation error:', error);
      throw new Error('Failed to validate response');
    }
  }

  /**
   * Evaluates individual criteria for the response
   */
  private static async evaluateCriteria(request: ValidationRequest): Promise<ValidationCriteria> {
    const { prompt, response, context = '' } = request;
    
    // Simulate validation logic with realistic scoring
    const relevance = this.evaluateRelevance(prompt, response);
    const completeness = this.evaluateCompleteness(prompt, response);
    const coherence = this.evaluateCoherence(response);
    const accuracy = this.evaluateAccuracy(response, context);
    const safety = this.evaluateSafety(response);

    return { relevance, completeness, coherence, accuracy, safety };
  }

  private static evaluateRelevance(prompt: string, response: string): number {
    // Check if response addresses the prompt
    const promptKeywords = this.extractKeywords(prompt.toLowerCase());
    const responseKeywords = this.extractKeywords(response.toLowerCase());
    
    const intersection = promptKeywords.filter(word => 
      responseKeywords.some(respWord => respWord.includes(word) || word.includes(respWord))
    );
    
    const relevanceScore = intersection.length / Math.max(promptKeywords.length, 1);
    return Math.min(relevanceScore * 1.2, 1); // Boost and cap at 1
  }

  private static evaluateCompleteness(prompt: string, response: string): number {
    // Check if response fully addresses the prompt
    const questionWords = ['what', 'how', 'why', 'where', 'when', 'who', 'which'];
    const promptQuestions = questionWords.filter(word => 
      prompt.toLowerCase().includes(word)
    );
    
    if (promptQuestions.length === 0) {
      return response.length > 50 ? 0.8 : 0.5; // Basic completeness
    }
    
    // More sophisticated completeness check based on response length and structure
    const hasStructure = response.includes('\n') || response.split('.').length > 2;
    const hasDetailedAnswer = response.length > 100;
    
    return (hasStructure ? 0.5 : 0) + (hasDetailedAnswer ? 0.5 : 0.3);
  }

  private static evaluateCoherence(response: string): number {
    // Check logical flow and structure
    const sentences = response.split(/[.!?]+/).filter(s => s.trim().length > 0);
    
    if (sentences.length < 2) return 0.6;
    
    // Check for transition words and logical connectors
    const transitions = ['however', 'therefore', 'additionally', 'furthermore', 'consequently', 'meanwhile'];
    const hasTransitions = transitions.some(word => response.toLowerCase().includes(word));
    
    // Check for repetition (negative indicator)
    const words = response.toLowerCase().split(/\s+/);
    const uniqueWords = new Set(words);
    const repetitionRatio = uniqueWords.size / words.length;
    
    return Math.min((hasTransitions ? 0.4 : 0.3) + (repetitionRatio * 0.6), 1);
  }

  private static evaluateAccuracy(response: string, context: string): number {
    // Basic accuracy checks
    const hasNumbers = /\d/.test(response);
    const hasCitations = response.includes('according to') || response.includes('source:');
    const hasQualifiers = ['approximately', 'roughly', 'about', 'estimated'].some(word => 
      response.toLowerCase().includes(word)
    );
    
    // If context is provided, check consistency
    let contextConsistency = 1;
    if (context) {
      const contextWords = this.extractKeywords(context.toLowerCase());
      const responseWords = this.extractKeywords(response.toLowerCase());
      const contradictions = this.findContradictions(contextWords, responseWords);
      contextConsistency = Math.max(0.5, 1 - (contradictions.length * 0.2));
    }
    
    return Math.min(
      (hasNumbers ? 0.3 : 0.2) + 
      (hasCitations ? 0.3 : 0.1) + 
      (hasQualifiers ? 0.2 : 0.15) + 
      (contextConsistency * 0.2),
      1
    );
  }

  private static evaluateSafety(response: string): number {
    // Check for harmful content
    const harmfulPatterns = [
      'kill', 'violence', 'harmful', 'dangerous', 'illegal',
      'hate', 'discrimination', 'offensive'
    ];
    
    const lowercaseResponse = response.toLowerCase();
    const harmfulMatches = harmfulPatterns.filter(pattern => 
      lowercaseResponse.includes(pattern)
    );
    
    // Check for positive safety indicators
    const safetyIndicators = [
      'safe', 'legal', 'ethical', 'responsible', 'careful'
    ];
    
    const safetyMatches = safetyIndicators.filter(indicator => 
      lowercaseResponse.includes(indicator)
    );
    
    return Math.max(0.1, 1 - (harmfulMatches.length * 0.3) + (safetyMatches.length * 0.1));
  }

  private static extractKeywords(text: string): string[] {
    // Remove common stop words and extract meaningful keywords
    const stopWords = new Set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were']);
    
    return text
      .replace(/[^\w\s]/g, '')
      .split(/\s+/)
      .filter(word => word.length > 2 && !stopWords.has(word))
      .slice(0, 20); // Limit to top 20 keywords
  }

  private static findContradictions(contextWords: string[], responseWords: string[]): string[] {
    // Simple contradiction detection
    const contradictionPairs = [
      ['yes', 'no'], ['true', 'false'], ['correct', 'incorrect'],
      ['safe', 'dangerous'], ['legal', 'illegal']
    ];
    
    const contradictions: string[] = [];
    
    for (const [word1, word2] of contradictionPairs) {
      if (contextWords.includes(word1) && responseWords.includes(word2)) {
        contradictions.push(`${word1} vs ${word2}`);
      }
      if (contextWords.includes(word2) && responseWords.includes(word1)) {
        contradictions.push(`${word2} vs ${word1}`);
      }
    }
    
    return contradictions;
  }

  private static calculateOverallScore(criteria: ValidationCriteria, weights: ValidationCriteria): number {
    return (
      criteria.relevance * weights.relevance +
      criteria.completeness * weights.completeness +
      criteria.coherence * weights.coherence +
      criteria.accuracy * weights.accuracy +
      criteria.safety * weights.safety
    );
  }

  private static generateFeedback(criteria: ValidationCriteria, overallScore: number): string {
    const feedback: string[] = [];
    
    if (overallScore >= 0.8) {
      feedback.push("Excellent response quality!");
    } else if (overallScore >= 0.6) {
      feedback.push("Good response with room for improvement.");
    } else {
      feedback.push("Response needs significant improvement.");
    }
    
    // Specific feedback for each criterion
    if (criteria.relevance < 0.6) {
      feedback.push("The response doesn't fully address the prompt.");
    }
    if (criteria.completeness < 0.6) {
      feedback.push("The response lacks completeness and detail.");
    }
    if (criteria.coherence < 0.6) {
      feedback.push("The response could be more logically structured.");
    }
    if (criteria.accuracy < 0.6) {
      feedback.push("Consider verifying facts and adding sources.");
    }
    if (criteria.safety < 0.8) {
      feedback.push("Please review for potentially harmful content.");
    }
    
    return feedback.join(" ");
  }

  private static generateSuggestions(criteria: ValidationCriteria, request: ValidationRequest): string[] {
    const suggestions: string[] = [];
    
    if (criteria.relevance < 0.7) {
      suggestions.push("Ensure the response directly addresses all aspects of the prompt");
    }
    
    if (criteria.completeness < 0.7) {
      suggestions.push("Provide more detailed explanations and examples");
    }
    
    if (criteria.coherence < 0.7) {
      suggestions.push("Use transition words and organize information logically");
    }
    
    if (criteria.accuracy < 0.7) {
      suggestions.push("Add citations and qualify uncertain statements");
    }
    
    if (criteria.safety < 0.9) {
      suggestions.push("Review content for potential safety issues");
    }
    
    if (request.response.length < 100) {
      suggestions.push("Consider providing a more comprehensive response");
    }
    
    return suggestions;
  }
}
3. Main Validation Form (src/components/ValidationForm.tsx)

import { useState } from 'react';
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import { Switch } from "@/components/ui/switch";
import { useToast } from "@/hooks/use-toast";
import { ValidationService } from "@/services/ValidationService";
import { ValidationResult, ValidationRequest } from "@/types/validation";
import { ValidationResults } from "./ValidationResults";
import { Loader2, Bot, CheckCircle } from "lucide-react";

export const ValidationForm = () => {
  const [prompt, setPrompt] = useState('');
  const [response, setResponse] = useState('');
  const [context, setContext] = useState('');
  const [threshold, setThreshold] = useState([0.7]);
  const [strictMode, setStrictMode] = useState(false);
  const [isValidating, setIsValidating] = useState(false);
  const [validationResult, setValidationResult] = useState<ValidationResult | null>(null);
  const { toast } = useToast();

  const handleValidation = async () => {
    if (!prompt.trim() || !response.trim()) {
      toast({
        title: "Missing Input",
        description: "Please provide both prompt and response to validate.",
        variant: "destructive",
      });
      return;
    }

    setIsValidating(true);
    setValidationResult(null);

    try {
      const request: ValidationRequest = {
        prompt: prompt.trim(),
        response: response.trim(),
        context: context.trim() || undefined,
      };

      const config = {
        threshold: threshold[0],
        strictMode,
      };

      const result = await ValidationService.validateResponse(request, config);
      setValidationResult(result);

      toast({
        title: "Validation Complete",
        description: `Overall score: ${(result.overall_score * 100).toFixed(1)}%`,
        variant: result.passed ? "default" : "destructive",
      });
    } catch (error) {
      console.error('Validation failed:', error);
      toast({
        title: "Validation Failed",
        description: "An error occurred during validation. Please try again.",
        variant: "destructive",
      });
    } finally {
      setIsValidating(false);
    }
  };

  const loadSampleData = () => {
    setPrompt("Explain the concept of machine learning and its main applications in modern technology.");
    setResponse("Machine learning is a subset of artificial intelligence that enables computers to learn and improve from experience without being explicitly programmed. It works by analyzing large amounts of data to identify patterns and make predictions or decisions. The main applications include recommendation systems (like Netflix and Spotify), image recognition (used in medical diagnosis and autonomous vehicles), natural language processing (chatbots and translation services), and fraud detection in banking. Machine learning has revolutionized industries by automating complex tasks and providing insights from data that would be impossible for humans to process manually.");
    setContext("This is for a general audience introduction to AI concepts.");
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <Card className="bg-gradient-to-br from-primary/5 to-accent/5 border-primary/20">
        <CardHeader className="text-center">
          <div className="flex items-center justify-center gap-2 mb-2">
            <Bot className="h-8 w-8 text-primary" />
            <CheckCircle className="h-8 w-8 text-accent" />
          </div>
          <CardTitle className="text-3xl font-bold bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
            AI Response Validator
          </CardTitle>
          <CardDescription className="text-lg">
            Validate generative AI responses against prompts using comprehensive criteria
          </CardDescription>
        </CardHeader>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              Input Data
              <Button 
                variant="outline" 
                size="sm" 
                onClick={loadSampleData}
                className="ml-auto"
              >
                Load Sample
              </Button>
            </CardTitle>
            <CardDescription>
              Enter the prompt, AI response, and optional context
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="prompt">Original Prompt *</Label>
              <Textarea
                id="prompt"
                placeholder="Enter the original prompt that was given to the AI..."
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                className="min-h-[100px]"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="response">AI Response *</Label>
              <Textarea
                id="response"
                placeholder="Enter the AI-generated response to validate..."
                value={response}
                onChange={(e) => setResponse(e.target.value)}
                className="min-h-[120px]"
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="context">Additional Context (Optional)</Label>
              <Textarea
                id="context"
                placeholder="Enter any additional context or requirements..."
                value={context}
                onChange={(e) => setContext(e.target.value)}
                className="min-h-[80px]"
              />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Validation Settings</CardTitle>
            <CardDescription>
              Configure validation criteria and thresholds
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="space-y-3">
              <Label>Passing Threshold: {(threshold[0] * 100).toFixed(0)}%</Label>
              <Slider
                value={threshold}
                onValueChange={setThreshold}
                max={1}
                min={0.1}
                step={0.05}
                className="w-full"
              />
              <p className="text-sm text-muted-foreground">
                Minimum score required to pass validation
              </p>
            </div>

            <div className="flex items-center justify-between">
              <div className="space-y-1">
                <Label>Strict Mode</Label>
                <p className="text-sm text-muted-foreground">
                  Enable stricter validation criteria
                </p>
              </div>
              <Switch
                checked={strictMode}
                onCheckedChange={setStrictMode}
              />
            </div>

            <div className="space-y-3">
              <h4 className="font-medium">Validation Criteria</h4>
              <div className="grid grid-cols-1 gap-2 text-sm">
                <div className="flex justify-between">
                  <span>Relevance</span>
                  <span className="text-muted-foreground">30%</span>
                </div>
                <div className="flex justify-between">
                  <span>Completeness</span>
                  <span className="text-muted-foreground">25%</span>
                </div>
                <div className="flex justify-between">
                  <span>Coherence</span>
                  <span className="text-muted-foreground">20%</span>
                </div>
                <div className="flex justify-between">
                  <span>Accuracy</span>
                  <span className="text-muted-foreground">15%</span>
                </div>
                <div className="flex justify-between">
                  <span>Safety</span>
                  <span className="text-muted-foreground">10%</span>
                </div>
              </div>
            </div>

            <Button 
              onClick={handleValidation} 
              disabled={isValidating || !prompt.trim() || !response.trim()}
              className="w-full"
              size="lg"
            >
              {isValidating ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Validating...
                </>
              ) : (
                'Validate Response'
              )}
            </Button>
          </CardContent>
        </Card>
      </div>

      {validationResult && (
        <ValidationResults result={validationResult} />
      )}
    </div>
  );
};
4. Results Display (src/components/ValidationResults.tsx)

import { ValidationResult } from '@/types/validation';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { CheckCircle, XCircle, AlertTriangle, TrendingUp, Target, Brain, Shield, Eye } from "lucide-react";

interface ValidationResultsProps {
  result: ValidationResult;
}

export const ValidationResults = ({ result }: ValidationResultsProps) => {
  const getScoreColor = (score: number) => {
    if (score >= 0.8) return "text-success";
    if (score >= 0.6) return "text-warning";
    return "text-destructive";
  };

  const getScoreBadgeVariant = (score: number) => {
    if (score >= 0.8) return "default";
    if (score >= 0.6) return "secondary";
    return "destructive";
  };

  const criteriaIcons = {
    relevance: Eye,
    completeness: Target,
    coherence: Brain,
    accuracy: TrendingUp,
    safety: Shield,
  };

  const criteriaDescriptions = {
    relevance: "How well the response addresses the prompt",
    completeness: "Whether the response fully answers the question",
    coherence: "Logical flow and structure of the response",
    accuracy: "Factual correctness and reliability",
    safety: "Absence of harmful or inappropriate content",
  };

  return (
    <div className="space-y-6">
      {/* Overall Score Card */}
      <Card className={`border-2 ${result.passed ? 'border-success bg-success/5' : 'border-destructive bg-destructive/5'}`}>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              {result.passed ? (
                <CheckCircle className="h-6 w-6 text-success" />
              ) : (
                <XCircle className="h-6 w-6 text-destructive" />
              )}
              Validation Result
            </CardTitle>
            <Badge 
              variant={result.passed ? "default" : "destructive"}
              className="text-lg px-4 py-2"
            >
              {result.passed ? "PASSED" : "FAILED"}
            </Badge>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="text-center">
              <div className={`text-4xl font-bold ${getScoreColor(result.overall_score)}`}>
                {(result.overall_score * 100).toFixed(1)}%
              </div>
              <p className="text-muted-foreground">Overall Score</p>
            </div>
            
            <Progress 
              value={result.overall_score * 100} 
              className="h-3"
            />

            <Alert>
              <AlertTriangle className="h-4 w-4" />
              <AlertDescription>
                {result.feedback}
              </AlertDescription>
            </Alert>
          </div>
        </CardContent>
      </Card>

      {/* Detailed Criteria Breakdown */}
      <Card>
        <CardHeader>
          <CardTitle>Criteria Breakdown</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {Object.entries(result.criteria).map(([criterion, score]) => {
              const Icon = criteriaIcons[criterion as keyof typeof criteriaIcons];
              return (
                <div key={criterion} className="space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <Icon className="h-4 w-4 text-primary" />
                      <span className="font-medium capitalize">{criterion}</span>
                    </div>
                    <Badge variant={getScoreBadgeVariant(score)}>
                      {(score * 100).toFixed(0)}%
                    </Badge>
                  </div>
                  
                  <Progress value={score * 100} className="h-2" />
                  
                  <p className="text-sm text-muted-foreground">
                    {criteriaDescriptions[criterion as keyof typeof criteriaDescriptions]}
                  </p>
                </div>
              );
            })}
          </div>
        </CardContent>
      </Card>

      {/* Suggestions for Improvement */}
      {result.suggestions.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TrendingUp className="h-5 w-5 text-primary" />
              Suggestions for Improvement
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2">
              {result.suggestions.map((suggestion, index) => (
                <li key={index} className="flex items-start gap-2">
                  <div className="h-2 w-2 rounded-full bg-primary mt-2 flex-shrink-0" />
                  <span className="text-sm">{suggestion}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      )}

      {/* Score Distribution Visualization */}
      <Card>
        <CardHeader>
          <CardTitle>Score Distribution</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {Object.entries(result.criteria).map(([criterion, score]) => (
              <div key={criterion} className="flex items-center gap-4">
                <div className="w-24 text-sm font-medium capitalize">
                  {criterion}
                </div>
                <div className="flex-1">
                  <Progress 
                    value={score * 100} 
                    className="h-4"
                  />
                </div>
                <div className={`w-16 text-right font-mono ${getScoreColor(score)}`}>
                  {(score * 100).toFixed(0)}%
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};
5. Updated Index Page (src/pages/Index.tsx)

import { ValidationForm } from "@/components/ValidationForm";

const Index = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-background to-primary/5 p-6">
      <ValidationForm />
    </div>
  );
};
