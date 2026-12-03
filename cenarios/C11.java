import java.util.ArrayList;
import java.util.List;

public class C11 {
    static final class Registro {
        private int valor;
        private final List<String> historico = new ArrayList<>();
        private final Visor painel;
        private final Log auditoria;

        Registro(Visor painel, Log auditoria) {
            this.painel = painel;
            this.auditoria = auditoria;
        }

        void atualizar(int novoValor) {
            if (novoValor < 0) throw new IllegalArgumentException("Negativo");
            if (valor == novoValor) return;
            valor = novoValor;
            historico.add("estoque=" + valor);
            painel.exibir(valor);
            auditoria.gravar(valor);
        }

        int valor() { return valor; }
        int mudancas() { return historico.size(); }
    }

    static final class Visor {
        private int ultimo;
        void exibir(int valor) { ultimo = valor; }
        int ultimo() { return ultimo; }
    }

    static final class Log {
        private final List<Integer> eventos = new ArrayList<>();
        void gravar(int valor) { eventos.add(valor); }
        int quantidade() { return eventos.size(); }
    }

    public static void main(String[] args) {
        Visor painel = new Visor();
        Log auditoria = new Log();
        Registro registro = new Registro(painel, auditoria);
        registro.atualizar(2);
        registro.atualizar(5);
        System.out.println(registro.valor());
        System.out.println(registro.mudancas());
        System.out.println(painel.ultimo());
        System.out.println(auditoria.quantidade());
    }
}
