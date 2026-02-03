/**
 * AI Service
 */

import type { QARequest, QAResponse } from "../types";
import api from "./api";

export const aiService = {
  /**
   * Generate summary for content
   */
  async generateSummary(content: string, maxLength?: number): Promise<string> {
    try {
      const response = await api.post<{ summary: string }>(
        "/ai/generate-summary",
        {
          content,
          max_length: maxLength || 500,
        },
      );
      return response.data.summary;
    } catch (error: any) {
      throw new Error(
        error.response?.data?.detail || "Failed to generate summary",
      );
    }
  },

  /**
   * Ask question (RAG-based)
   */
  async askQuestion(request: QARequest): Promise<QAResponse> {
    try {
      const response = await api.post<QAResponse>("/ai/qa", request);
      return response.data;
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || "Failed to get answer");
    }
  },
};
