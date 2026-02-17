using System;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;

namespace ForecastVisualizationClient
{
    /// <summary>
    /// .NET client for Forecast Visualization Plugin
    /// Example integration showing how to consume the Python REST API from C#
    /// </summary>
    public class ForecastClient
    {
        private readonly HttpClient _httpClient;
        private readonly string _baseUrl;

        public ForecastClient(string baseUrl = "http://localhost:5000")
        {
            _baseUrl = baseUrl;
            _httpClient = new HttpClient
            {
                BaseAddress = new Uri(_baseUrl)
            };
        }

        /// <summary>
        /// Get list of available part numbers
        /// </summary>
        public async Task<PartsResponse> GetPartsAsync()
        {
            var response = await _httpClient.GetAsync("/api/parts");
            response.EnsureSuccessStatusCode();
            
            var json = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<PartsResponse>(json);
        }

        /// <summary>
        /// Get summary statistics
        /// </summary>
        public async Task<StatsResponse> GetStatsAsync()
        {
            var response = await _httpClient.GetAsync("/api/stats");
            response.EnsureSuccessStatusCode();
            
            var json = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<StatsResponse>(json);
        }

        /// <summary>
        /// Get forecast data with optional filters
        /// </summary>
        public async Task<ForecastResponse> GetForecastDataAsync(
            string partNumber = null,
            string startDate = null,
            string endDate = null)
        {
            var queryParams = new StringBuilder("?format=json");
            
            if (!string.IsNullOrEmpty(partNumber))
                queryParams.Append($"&part_number={Uri.EscapeDataString(partNumber)}");
            if (!string.IsNullOrEmpty(startDate))
                queryParams.Append($"&start_date={startDate}");
            if (!string.IsNullOrEmpty(endDate))
                queryParams.Append($"&end_date={endDate}");

            var response = await _httpClient.GetAsync($"/api/forecast{queryParams}");
            response.EnsureSuccessStatusCode();
            
            var json = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<ForecastResponse>(json);
        }

        /// <summary>
        /// Get forecast chart as HTML
        /// </summary>
        public async Task<string> GetForecastChartHtmlAsync(
            string partNumber = null,
            string startDate = null,
            string endDate = null)
        {
            var queryParams = new StringBuilder("?format=html");
            
            if (!string.IsNullOrEmpty(partNumber))
                queryParams.Append($"&part_number={Uri.EscapeDataString(partNumber)}");
            if (!string.IsNullOrEmpty(startDate))
                queryParams.Append($"&start_date={startDate}");
            if (!string.IsNullOrEmpty(endDate))
                queryParams.Append($"&end_date={endDate}");

            var response = await _httpClient.GetAsync($"/api/forecast{queryParams}");
            response.EnsureSuccessStatusCode();
            
            return await response.Content.ReadAsStringAsync();
        }

        /// <summary>
        /// Generate custom chart from your own data
        /// </summary>
        public async Task<ChartResponse> GenerateCustomChartAsync(CustomChartRequest request)
        {
            var json = JsonSerializer.Serialize(request);
            var content = new StringContent(json, Encoding.UTF8, "application/json");
            
            var response = await _httpClient.PostAsync("/api/chart", content);
            response.EnsureSuccessStatusCode();
            
            var responseJson = await response.Content.ReadAsStringAsync();
            return JsonSerializer.Deserialize<ChartResponse>(responseJson);
        }

        /// <summary>
        /// Check if service is healthy
        /// </summary>
        public async Task<bool> IsHealthyAsync()
        {
            try
            {
                var response = await _httpClient.GetAsync("/health");
                return response.IsSuccessStatusCode;
            }
            catch
            {
                return false;
            }
        }
    }

    // Response Models
    public class PartsResponse
    {
        public bool Success { get; set; }
        public string[] Parts { get; set; }
        public int Count { get; set; }
    }

    public class StatsResponse
    {
        public bool Success { get; set; }
        public Stats Stats { get; set; }
    }

    public class Stats
    {
        public int TotalRecords { get; set; }
        public int UniqueParts { get; set; }
        public string[] DateRange { get; set; }
        public double AvgConsumption { get; set; }
        public double MaxConsumption { get; set; }
        public double MinConsumption { get; set; }
    }

    public class ForecastResponse
    {
        public bool Success { get; set; }
        public ForecastData Data { get; set; }
        public Filters Filters { get; set; }
    }

    public class ForecastData
    {
        public string[] Timestamps { get; set; }
        public double[] Actual { get; set; }
        public double[] Forecast_7day { get; set; }
        public double[] Forecast_30day { get; set; }
        public double[] Lower_bound { get; set; }
        public double[] Upper_bound { get; set; }
    }

    public class Filters
    {
        public string PartNumber { get; set; }
        public string StartDate { get; set; }
        public string EndDate { get; set; }
    }

    public class CustomChartRequest
    {
        public string[] Timestamps { get; set; }
        public double[] Actual { get; set; }
        public double[] Forecast_7day { get; set; }
        public double[] Forecast_30day { get; set; }
        public double[] Lower_bound { get; set; }
        public double[] Upper_bound { get; set; }
        public string Title { get; set; }
    }

    public class ChartResponse
    {
        public bool Success { get; set; }
        public string Html { get; set; }
    }

    // Example Usage
    class Program
    {
        static async Task Main(string[] args)
        {
            var client = new ForecastClient("http://localhost:5000");

            // Check health
            if (!await client.IsHealthyAsync())
            {
                Console.WriteLine("Service is not available!");
                return;
            }

            // Get statistics
            var stats = await client.GetStatsAsync();
            Console.WriteLine($"Total Records: {stats.Stats.TotalRecords}");
            Console.WriteLine($"Unique Parts: {stats.Stats.UniqueParts}");

            // Get parts list
            var parts = await client.GetPartsAsync();
            Console.WriteLine($"\nAvailable Parts: {parts.Count}");
            foreach (var part in parts.Parts.Take(5))
            {
                Console.WriteLine($"  - {part}");
            }

            // Get forecast data for a specific part
            var forecast = await client.GetForecastDataAsync(
                partNumber: parts.Parts[0],
                startDate: "2023-01-01",
                endDate: "2023-12-31"
            );

            Console.WriteLine($"\nForecast Data Points: {forecast.Data.Timestamps.Length}");
            Console.WriteLine($"First Date: {forecast.Data.Timestamps[0]}");
            Console.WriteLine($"Last Date: {forecast.Data.Timestamps[^1]}");

            // Get chart HTML (can be embedded in web view)
            var chartHtml = await client.GetForecastChartHtmlAsync(
                partNumber: parts.Parts[0]
            );
            
            // Save to file for viewing
            await File.WriteAllTextAsync("forecast_chart.html", chartHtml);
            Console.WriteLine("\nChart saved to forecast_chart.html");
        }
    }
}
