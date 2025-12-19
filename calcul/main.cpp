#include "crow_all.h"
#include <iostream>
#include <vector>
#include <cmath>
#include <algorithm>
#include <ctime>

struct NPVParams {
    double initial_investment;
    double annual_maintenance;
    double expected_revenue;
    double discount_rate;
    int years;
};

class CalculEngine {
public:
    double calculate_npv(NPVParams p) {
        double npv = -p.initial_investment;
        for (int t = 1; t <= p.years; ++t) {
            double profit = p.expected_revenue - p.annual_maintenance;
            npv += profit / std::pow(1 + p.discount_rate, t);
        }
        return npv;
    }

    struct SimResult {
        std::vector<double> trend;
        double survival;
    };

    SimResult simulate_turf_health(double start_ghi, int days) {
        SimResult res;
        int failure_count = 0;
        const int iterations = 100000; 

        for (int i = 0; i < iterations; ++i) {
            double temp_ghi = start_ghi;
            bool failed = false;
            for (int d = 0; d < days; ++d) {
                double stress = (std::rand() % 31) / 10.0 - 1.5; 
                
                stress -= 0.5; 

                if ((std::rand() % 100) < 5) {
                    stress -= (std::rand() % 10);
                }

                temp_ghi += stress;
                temp_ghi = std::min(100.0, std::max(0.0, temp_ghi));
                
                if (temp_ghi < 55.0) { 
                    failed = true;
                    break;
                }
            }
            if (failed) failure_count++;
        }


        double current_ghi = start_ghi;
        for (int d = 0; d < days; ++d) {
            current_ghi -= 0.3; 
            current_ghi += (std::rand() % 10) / 10.0 - 0.5;
            current_ghi = std::min(100.0, std::max(0.0, current_ghi));
            res.trend.push_back(current_ghi);
        }

        res.survival = 1.0 - (double(failure_count) / iterations);
        return res;
    }
};


int main() {
    std::srand(std::time(0));
    crow::SimpleApp app;
    CalculEngine engine;

    CROW_ROUTE(app, "/")([]() {
        return "Calcul R&D API v1.0 Operational";
    });

    CROW_ROUTE(app, "/npv").methods(crow::HTTPMethod::POST)([&engine](const crow::request& req) {
        auto x = crow::json::load(req.body);
        if (!x) return crow::response(400, "Invalid JSON");

        NPVParams p;
        p.initial_investment = x["initial_investment"].d();
        p.annual_maintenance = x["annual_maintenance"].d();
        p.expected_revenue = x["expected_revenue"].d();
        p.discount_rate = x["discount_rate"].d();
        p.years = x["years"].i();

        double result = engine.calculate_npv(p);
        
        crow::json::wvalue res;
        res["npv"] = result;
        res["status"] = "success";
        return crow::response(res.dump());
    });

    CROW_ROUTE(app, "/simulate").methods(crow::HTTPMethod::POST)([&engine](const crow::request& req) {
        auto x = crow::json::load(req.body);
        if (!x) return crow::response(400, "Invalid JSON");

        double start_ghi = x["start_ghi"].d();
        int days = x["days"].i();

        auto sim = engine.simulate_turf_health(start_ghi, days);

        crow::json::wvalue res;
        res["survival_probability"] = sim.survival;
        
        std::vector<crow::json::wvalue> trend_json;
        for (double val : sim.trend) trend_json.push_back(val);
        res["trend"] = std::move(trend_json);
        
        return crow::response(res.dump());
    });

    std::cout << "Calcul API Service listening on port 8080..." << std::endl;
    app.port(8080).multithreaded().run();
}
